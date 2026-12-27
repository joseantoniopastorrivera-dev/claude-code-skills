"""Tests for normalize.py and classify.py.

Every test builds its own git repos and Downloads folder under tmp_path: nothing
touches the real Downloads, C:/dev or the Recycle Bin.
"""
import json
import os
import platform
import shutil
import struct
import subprocess
import sys
import zipfile
import zlib

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
import classify  # noqa: E402
import normalize  # noqa: E402

TABLE = {'psp': ['psp', 'hilos'], 'di': ['interfaces', 'di'], 'ad': ['jdbc', 'ad']}


def git_repo(path, files):
    """Creates a git repo with the given {relative path: content} and one commit."""
    path.mkdir(parents=True, exist_ok=True)
    for rel, content in files.items():
        f = path / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content, encoding='utf-8')
    run = lambda *a: subprocess.run(['git', '-C', str(path), *a], check=True, capture_output=True)  # noqa: E731
    run('init', '-q')
    run('-c', 'user.name=t', '-c', 'user.email=t@example.com', 'add', '-A')
    run('-c', 'user.name=t', '-c', 'user.email=t@example.com', 'commit', '-qm', 'init')
    return path


def status(repo):
    return subprocess.run(['git', '-C', str(repo), 'status', '--porcelain'],
                          capture_output=True, text=True).stdout


# ---------- normalize.py ----------

@pytest.mark.parametrize('name, ext, expected', [
    ('UT1.2 Gestión #C', '.PDF', 'ut1-2-gestion-csharp.pdf'),
    ('Tema 3 FINAL (1)', '.pdf', 'tema-3-final-1.pdf'),
    ('  Año  2026__Ñandú ', '', 'ano-2026-nandu'),
    ('UT1.2 Gestión C#', '.pdf', 'ut1-2-gestion-csharp.pdf'),
    ('c# basico', '', 'csharp-basico'),
    ('#Corrección', '', 'correccion'),  # not C#: the C starts a word
    ('ABC#', '', 'abcsharp'),
    ('Intro a F#', '.pdf', 'intro-a-fsharp.pdf'),
    ('Tema #3', '.pdf', 'tema-3.pdf'),
])
def test_normalize_rule(name, ext, expected):
    assert normalize.normalize(name, ext) == expected


def test_plan_skips_untouchable_folders_and_packages(tmp_path):
    repo = git_repo(tmp_path / 'r', {
        'UT1 Apuntes/Tema 1.pdf': 'x',
        'docs/Mi Informe.pdf': 'x',
        'src/main/java/com/Example/App.java': 'package com.Example;\nclass App {}',
        'Lib/MiPaquete/__init__.py': '',
        'Lib/MiPaquete/Notas.txt': 'x',
    })
    files, folders, collisions, _ = normalize.plan(str(repo))
    assert files == {'UT1 Apuntes/Tema 1.pdf': 'tema-1.pdf'}
    assert folders == {'UT1 Apuntes': 'ut1-apuntes', 'Lib': 'lib'}  # MiPaquete is a Python package
    assert collisions == []


def test_plan_reports_collisions(tmp_path):
    repo = git_repo(tmp_path / 'r', {'Tema 1.pdf': 'a', 'tema-1.pdf': 'b'})
    _, _, collisions, _ = normalize.plan(str(repo))
    assert sorted(collisions[0]) == ['Tema 1.pdf', 'tema-1.pdf']


def test_execute_renames_with_history_and_case_only_change(tmp_path):
    repo = git_repo(tmp_path / 'r', {'UT1/Tema.PDF': 'x', 'UT1/Otro Doc.docx': 'y'})
    log = tmp_path / 'log.json'
    normalize.execute(str(repo), str(log))
    assert sorted(p.name for p in (repo / 'ut1').iterdir()) == ['otro-doc.docx', 'tema.pdf']
    lines = status(repo).splitlines()
    assert lines and all(line.startswith('R') for line in lines)  # renames, never D plus ??
    assert json.loads(log.read_text(encoding='utf-8'))['errors'] == []


def test_execute_skips_repo_with_uncommitted_changes(tmp_path):
    repo = git_repo(tmp_path / 'r', {'Tema 1.pdf': 'x'})
    (repo / 'nuevo.txt').write_text('x', encoding='utf-8')
    log = tmp_path / 'log.json'
    normalize.execute(str(repo), str(log))
    assert (repo / 'Tema 1.pdf').exists()
    assert 'uncommitted' in json.loads(log.read_text(encoding='utf-8'))['errors'][0]


def test_references_only_change_paths_inside_backticks(tmp_path):
    repo = git_repo(tmp_path / 'r', {'README.md': 'See `UT1 Apuntes/x` and UT1 Apuntes here.\n'})
    log = tmp_path / 'log.json'
    log.write_text(json.dumps({'renamed': {str(repo): [['UT1 Apuntes', 'ut1-apuntes']]}}), encoding='utf-8')
    normalize.references(str(log))
    assert (repo / 'README.md').read_text(encoding='utf-8') == 'See `ut1-apuntes/x` and UT1 Apuntes here.\n'


def script(name, *args):
    """Runs a script as the skill does and returns the finished process."""
    path = os.path.join(os.path.dirname(__file__), '..', 'scripts', name)
    return subprocess.run([sys.executable, '-I', '-X', 'utf8', path, *map(str, args)],
                          capture_output=True, text=True, encoding='utf-8')


def test_hidden_folders_and_their_contents_are_never_renamed(tmp_path):
    repo = git_repo(tmp_path / 'r', {f'{d}/Mi Guia.pdf': 'x' for d in
                                     ('.mvn', '.husky', '.devcontainer', '.gitlab', '.github', 'sub/.config')})
    assert normalize.plan(str(repo))[:2] == ({}, {})


def test_names_without_latin_letters_are_kept_and_reported(tmp_path):
    repo = git_repo(tmp_path / 'r', {'日本語.pdf': 'a', '日本/Tema 1.pdf': 'b', 'Тема 2.pdf': 'c',
                                     '¿¿.pdf': 'd', 'Tema 3.pdf': 'e'})
    files, folders, _, kept = normalize.plan(str(repo))
    assert files == {'日本/Tema 1.pdf': 'tema-1.pdf', 'Tema 3.pdf': 'tema-3.pdf'}
    assert folders == {}
    assert kept == sorted(['日本語.pdf', '日本', 'Тема 2.pdf', '¿¿.pdf'])
    plan = tmp_path / 'plan.md'
    assert script('normalize.py', repo, '--output', plan).returncode == 0
    assert all(name in plan.read_text(encoding='utf-8') for name in kept)
    r = script('normalize.py', repo, '--execute', '--log', tmp_path / 'log.json')
    assert r.returncode == 0, r.stdout + r.stderr
    assert (repo / '日本' / 'tema-1.pdf').exists() and (repo / '日本語.pdf').exists()


def renamed(tmp_path, files):
    """Renames a repo with these files, updates its references and returns (repo, output)."""
    repo, log = git_repo(tmp_path / 'r', files), tmp_path / 'log.json'
    normalize.execute(str(repo), str(log))
    r = script('normalize.py', '--references', log)
    assert r.returncode == 0, r.stderr
    return repo, r.stdout


def test_references_leave_an_untouched_file_with_the_same_name(tmp_path):
    repo, out = renamed(tmp_path, {
        'docs/Tema 1.pdf': 'a', 'UT1 Apuntes/Tema 1.pdf': 'b', 'docs/Mi Tema 2.pdf': 'c', 'Tema 2.pdf': 'd',
        'README.md': 'Web `docs/Tema 1.pdf`, notes `UT1 Apuntes/Tema 1.pdf`, `cat UT1 Apuntes/Tema 1.pdf`,\n'
                     'either `Tema 1.pdf`, `docs/Mi Tema 2.pdf`, `Tema 2.pdf`\n',
        'UT1 Apuntes/notas.md': 'Read `Tema 1.pdf` and `../docs/Tema 1.pdf`\n'})
    assert (repo / 'README.md').read_text(encoding='utf-8') == (
        'Web `docs/Tema 1.pdf`, notes `ut1-apuntes/tema-1.pdf`, `cat ut1-apuntes/tema-1.pdf`,\n'
        'either `Tema 1.pdf`, `docs/Mi Tema 2.pdf`, `tema-2.pdf`\n')
    assert (repo / 'ut1-apuntes' / 'notas.md').read_text(encoding='utf-8') == (
        'Read `tema-1.pdf` and `../docs/Tema 1.pdf`\n')
    assert 'CHECK README.md: `Tema 1.pdf`' in out  # it could be either: the user decides


def test_references_update_the_target_of_links(tmp_path):
    repo, _ = renamed(tmp_path, {
        'UT1 Tablas/Práctica 1 (corregida).pdf': 'a', 'UT1 Tablas/C#.pdf': 'b', 'docs/Tema 1.pdf': 'c',
        'UT1 Tablas/Tema 1.pdf': 'd', 'Mi Web/Plan.txt': 'e',
        'README.md': '[a](UT1%20Tablas/Pr%C3%A1ctica%201%20(corregida).pdf#page=2 "UT1 Tablas") '
                     '[b](<UT1 Tablas/Práctica 1 (corregida).pdf>) [c](docs/Tema%201.pdf) [d](./UT1%20Tablas/C%23.pdf) '
                     '[e](https://example.com/UT1%20Tablas/C%23.pdf) [f](Mi%20Web/Plan%20B.txt)\n',
        'UT1 Tablas/notas.md': '![x](Tema%201.pdf) [y](../docs/Tema%201.pdf) [z](../UT1%20Tablas/)\n'})
    assert (repo / 'README.md').read_text(encoding='utf-8') == (
        '[a](ut1-tablas/practica-1-corregida.pdf#page=2 "UT1 Tablas") '
        '[b](<ut1-tablas/practica-1-corregida.pdf>) [c](docs/Tema%201.pdf) [d](./ut1-tablas/csharp.pdf) '
        '[e](https://example.com/UT1%20Tablas/C%23.pdf) [f](mi-web/Plan%20B.txt)\n')
    assert (repo / 'ut1-tablas' / 'notas.md').read_text(encoding='utf-8') == (
        '![x](tema-1.pdf) [y](../docs/Tema%201.pdf) [z](../ut1-tablas/)\n')


def test_a_worktree_is_a_repo(tmp_path):
    repo = git_repo(tmp_path / 'r', {'Tema 1.pdf': 'x'})
    tree = tmp_path / 'dev' / 'tree'
    subprocess.run(['git', '-C', str(repo), 'worktree', 'add', '-q', str(tree)], check=True, capture_output=True)
    assert normalize.repos_under(str(tree)) == [str(tree)]
    assert normalize.repos_under(str(tmp_path / 'dev')) == [str(tree)]
    assert script('normalize.py', tree, '--execute', '--log', tmp_path / 'log.json').returncode == 0
    assert (tree / 'tema-1.pdf').exists()
    assert classify.inside_a_repo(str(tree / 'ut1' / 'x.pdf'), str(tmp_path / 'dev'))


@pytest.mark.parametrize('action', [[], ['--execute']])
def test_normalize_stops_without_a_usable_repo(tmp_path, action):
    (tmp_path / 'plain').mkdir()
    (tmp_path / 'broken').mkdir()
    (tmp_path / 'broken' / '.git').write_text('gitdir: /nowhere', encoding='utf-8')  # its repo was deleted
    out = ['--log', tmp_path / 'log.json', '--output', tmp_path / 'plan.md']
    for folder, message in (('plain', 'no git repo'), ('missing', 'no such folder'), ('broken', 'broken: ')):
        r = script('normalize.py', tmp_path / folder, *action, *out)
        assert r.returncode == 1 and message in r.stderr and 'Nothing has been renamed' in r.stderr, r
        assert 'Traceback' not in r.stderr


def test_execute_exits_with_1_when_it_skips_a_repo(tmp_path):
    git_repo(tmp_path / 'dev' / 'a', {'Tema 1.pdf': 'a', 'tema-1-.pdf': 'b'})
    good = git_repo(tmp_path / 'dev' / 'b', {'Tema 1.pdf': 'a'})
    log = tmp_path / 'log.json'
    r = script('normalize.py', tmp_path / 'dev', '--execute', '--log', log)
    assert r.returncode == 1 and 'ERROR' in r.stdout
    assert (good / 'tema-1.pdf').exists()  # the other repos are renamed, and the log says so
    assert json.loads(log.read_text(encoding='utf-8'))['renamed'] == {str(good): [['Tema 1.pdf', 'tema-1.pdf']]}


@pytest.mark.parametrize('ignored', [False, True])
def test_execute_never_moves_a_folder_into_an_existing_one(tmp_path, ignored):
    """Git reports neither an empty folder nor an ignored one, and `git mv` would move into it."""
    repo = git_repo(tmp_path / 'r', {'Tema 1/a.pdf': 'x', '.gitignore': 'tema-1/\n'})
    (repo / 'tema-1').mkdir()
    if ignored:
        (repo / 'tema-1/mine.txt').write_text('y', encoding='utf-8')
    errors = normalize.execute(str(repo), str(tmp_path / 'log.json'))
    assert len(errors) == 1 and 'already exists' in errors[0]
    assert (repo / 'Tema 1/a.pdf').read_text(encoding='utf-8') == 'x'
    assert os.listdir(repo / 'tema-1') == (['mine.txt'] if ignored else [])
    assert status(repo) == ''


def test_execute_renames_nothing_if_the_log_cannot_be_saved(tmp_path):
    repo = git_repo(tmp_path / 'r', {'Tema 1.pdf': 'x'})
    r = script('normalize.py', repo, '--execute', '--log', tmp_path / 'missing' / 'log.json')
    assert r.returncode == 1 and 'Traceback' not in r.stderr
    assert (repo / 'Tema 1.pdf').exists()


# ---------- classify.py ----------

@pytest.fixture
def world(tmp_path):
    """A dev root with two subject repos and an empty Downloads folder."""
    dev = tmp_path / 'dev'
    git_repo(dev / 'psp', {'ut3-hilos/apuntes/.keep': '', 'ut1-procesos/.keep': ''})
    git_repo(dev / 'di', {'ut1-ipo/.keep': '', 'ut1-extra/.keep': ''})
    downloads = tmp_path / 'Downloads'
    downloads.mkdir()
    return dev, downloads


def plan_of(dev, downloads):
    entries, ignored = classify.make_plan(str(downloads), str(dev), TABLE)
    return {os.path.relpath(e['source'], downloads).replace('\\', '/'): e for e in entries}, ignored


def test_classify_states(world):
    dev, downloads = world
    for name in ('Tema 3 Hilos PSP.pdf', 'Tema 7 PSP.pdf', 'Hilos sin unidad PSP.pdf',
                 'Receta de cocina.pdf', 'UT1 interfaces.pdf', 'worksheet_524271 psp ut3.pdf'):
        (downloads / name).write_bytes(name.encode())
    plan, _ = plan_of(dev, downloads)
    safe = plan['Tema 3 Hilos PSP.pdf']
    assert safe['status'] == 'safe'
    assert safe['target'] == os.path.join(str(dev), 'psp', 'ut3-hilos', 'apuntes', 'tema-3-hilos-psp.pdf')
    assert plan['Tema 7 PSP.pdf']['status'] == 'new-unit'
    assert plan['Hilos sin unidad PSP.pdf']['reason'] == 'clear subject, unknown unit'
    assert plan['Receta de cocina.pdf']['status'] == 'unsure'
    assert plan['UT1 interfaces.pdf']['candidates'] == ['ut1-extra', 'ut1-ipo']  # two folders for unit 1
    assert plan['worksheet_524271 psp ut3.pdf']['opaque_name'] is True
    assert safe['opaque_name'] is False


def test_folder_name_wins_and_loose_images_are_ignored(world):
    dev, downloads = world
    unit = downloads / 'ut3 psp'
    (unit / 'Ejemplos').mkdir(parents=True)
    (unit / 'Ejemplos' / 'Captura.png').write_bytes(b'img')
    (unit / 'Interfaces DI.pdf').write_bytes(b'doc')  # the file name says DI, the folder says PSP
    (downloads / 'meme.png').write_bytes(b'meme')
    (downloads / 'netbeans').mkdir()
    plan, ignored = plan_of(dev, downloads)
    assert plan['ut3 psp/Interfaces DI.pdf']['repo'] == 'psp'
    assert plan['ut3 psp/Ejemplos/Captura.png']['target'].endswith(os.path.join('ejemplos', 'captura.png'))
    assert 'meme.png' not in plan
    assert ignored == ['netbeans']


def test_duplicates_and_collisions(world):
    dev, downloads = world
    (dev / 'psp' / 'ut1-procesos' / 'guardado.pdf').write_bytes(b'same')
    (dev / 'psp' / 'ut3-hilos' / 'apuntes' / 'tema-3-psp.pdf').write_bytes(b'old version')
    (downloads / 'Copia cualquiera.pdf').write_bytes(b'same')
    (downloads / 'Libro psp ut1.pdf').write_bytes(b'book')
    (downloads / 'Libro psp ut1 (1).pdf').write_bytes(b'book')
    (downloads / 'Tema 3 PSP.pdf').write_bytes(b'new version')
    plan, _ = plan_of(dev, downloads)
    assert plan['Copia cualquiera.pdf']['status'] == 'duplicate'  # already in a repo, any name
    assert plan['Libro psp ut1.pdf']['status'] == 'safe'  # the shortest name stays
    assert plan['Libro psp ut1 (1).pdf']['status'] == 'duplicate'
    assert plan['Tema 3 PSP.pdf']['status'] == 'collision'


def test_archives_get_their_own_status_and_are_never_moved(world, tmp_path, capsys):
    dev, downloads = world
    (downloads / 'Garaje PSP ut3.rar').write_bytes(b'rar')
    (downloads / 'Garaje PSP ut3 (1).rar').write_bytes(b'rar')  # the browser's second copy
    (downloads / 'fotos.zip').write_bytes(b'zip')
    (downloads / 'ut1 psp').mkdir()
    (downloads / 'ut1 psp' / 'Ejercicios.ZIP').write_bytes(b'inner zip')
    entries, _ = classify.make_plan(str(downloads), str(dev), TABLE)
    plan = {os.path.relpath(e['source'], downloads).replace('\\', '/'): e for e in entries}
    rar = plan['Garaje PSP ut3.rar']
    assert (rar['status'], rar['target'], rar['repo'], rar['unit']) == ('archive', None, 'psp', 3)
    assert plan['Garaje PSP ut3 (1).rar']['status'] == 'duplicate'
    assert plan['Garaje PSP ut3 (1).rar']['duplicate_of'] == rar['source']
    assert (plan['fotos.zip']['status'], plan['fotos.zip']['repo']) == ('archive', None)
    assert (plan['ut1 psp/Ejercicios.ZIP']['status'], plan['ut1 psp/Ejercicios.ZIP']['unit']) == ('archive', 1)
    classify.show(entries, [], str(downloads))
    assert '[archive] fotos.zip' in capsys.readouterr().out
    plan_file = tmp_path / 'plan.json'
    plan_file.write_text(json.dumps(entries), encoding='utf-8')
    classify.execute(str(plan_file), str(dev), str(downloads))
    assert (downloads / 'Garaje PSP ut3.rar').exists() and (downloads / 'fotos.zip').exists()
    assert (downloads / 'ut1 psp' / 'Ejercicios.ZIP').exists()


def test_an_extracted_archive_folder_classifies_its_documents_only(world):
    dev, downloads = world
    unit = downloads / 'ut3 psp garaje'  # the folder the skill extracts an archive into
    (unit / 'models').mkdir(parents=True)
    (unit / 'Enunciado Garaje.pdf').write_bytes(b'statement')
    (unit / 'models' / 'garaje.py').write_bytes(b'code')
    plan, _ = plan_of(dev, downloads)
    assert plan['ut3 psp garaje/Enunciado Garaje.pdf']['status'] == 'safe'
    assert 'ut3 psp garaje/models/garaje.py' not in plan  # code is left for the user to place


def test_execute_moves_safe_never_overwrites_and_cleans_empty_folders(world, tmp_path):
    dev, downloads = world
    (downloads / 'ut1 psp').mkdir()
    (downloads / 'ut1 psp' / 'Procesos.pdf').write_bytes(b'p')
    (downloads / 'Tema 3 PSP.pdf').write_bytes(b't')
    entries, _ = classify.make_plan(str(downloads), str(dev), TABLE)
    plan_file = tmp_path / 'plan.json'
    plan_file.write_text(json.dumps(entries), encoding='utf-8')
    target = dev / 'psp' / 'ut3-hilos' / 'apuntes' / 'tema-3-psp.pdf'
    target.write_bytes(b'appeared after the dry run')
    classify.execute(str(plan_file), str(dev), str(downloads))
    assert (dev / 'psp' / 'ut1-procesos' / 'procesos.pdf').read_bytes() == b'p'
    assert not (downloads / 'ut1 psp').exists()  # left empty, removed
    assert target.read_bytes() == b'appeared after the dry run'  # not overwritten
    assert (downloads / 'Tema 3 PSP.pdf').exists()


def test_execute_refuses_targets_outside_the_repos(world, tmp_path):
    dev, downloads = world
    (downloads / 'x.pdf').write_bytes(b'x')
    outside = tmp_path / 'outside' / 'x.pdf'
    plan_file = tmp_path / 'plan.json'
    plan_file.write_text(json.dumps([{'source': str(downloads / 'x.pdf'), 'target': str(outside),
                                      'status': 'safe'}]), encoding='utf-8')
    classify.execute(str(plan_file), str(dev), str(downloads))
    assert not outside.exists() and (downloads / 'x.pdf').exists()


def test_execute_skips_a_file_open_in_another_program_and_goes_on(world, tmp_path, monkeypatch, capsys):
    dev, downloads = world
    (downloads / 'Tema 3 PSP.pdf').write_bytes(b'open in Word')
    (downloads / 'Procesos psp ut1.pdf').write_bytes(b'p')
    entries, _ = classify.make_plan(str(downloads), str(dev), TABLE)
    plan_file = tmp_path / 'plan.json'
    plan_file.write_text(json.dumps(entries), encoding='utf-8')
    real_move = classify.shutil.move

    def move(src, dst):  # what Windows does with a locked file: it copies it, then cannot remove it
        if src.endswith('Tema 3 PSP.pdf'):
            classify.shutil.copy2(src, dst)
            raise PermissionError(32, 'in use by another process')
        return real_move(src, dst)
    monkeypatch.setattr(classify.shutil, 'move', move)
    classify.execute(str(plan_file), str(dev), str(downloads))
    assert (downloads / 'Tema 3 PSP.pdf').exists()
    assert not (dev / 'psp' / 'ut3-hilos' / 'apuntes' / 'tema-3-psp.pdf').exists()  # no half copy
    assert (dev / 'psp' / 'ut1-procesos' / 'procesos-psp-ut1.pdf').exists()  # the rest still moves
    assert 'Tema 3 PSP.pdf: in use by another program' in capsys.readouterr().out


@pytest.mark.parametrize('system, gio, expected', [
    ('Windows', None, 'powershell'),
    ('Linux', '/usr/bin/gio', 'gio'),
    ('Linux', None, None),
])
def test_recycle_command_per_system(monkeypatch, system, gio, expected):
    monkeypatch.setattr(classify.platform, 'system', lambda: system)
    monkeypatch.setattr(classify.shutil, 'which', lambda name: gio)
    command = classify.recycle_command('/tmp/a b.pdf')
    if expected is None:
        assert command is None
    else:
        assert command[0][0] == expected
        assert '/tmp/a b.pdf' not in ' '.join(command[0][:-1])  # the path never goes into PowerShell code


def test_trash_only_sends_still_identical_duplicates(world, tmp_path, monkeypatch):
    dev, downloads = world
    kept = dev / 'psp' / 'ut1-procesos' / 'kept.pdf'
    kept.write_bytes(b'same')
    (downloads / 'dup.pdf').write_bytes(b'same')
    (downloads / 'changed.pdf').write_bytes(b'now different')
    plan_file = tmp_path / 'plan.json'
    plan_file.write_text(json.dumps([
        {'source': str(downloads / 'dup.pdf'), 'status': 'duplicate', 'duplicate_of': str(kept), 'target': None},
        {'source': str(downloads / 'changed.pdf'), 'status': 'duplicate', 'duplicate_of': str(kept), 'target': None},
    ]), encoding='utf-8')
    sent = []
    monkeypatch.setattr(classify, 'recycle_command', lambda path: (['fake'], None))
    monkeypatch.setattr(classify, 'to_recycle_bin', lambda path: sent.append(path))  # None: sent
    classify.trash(str(plan_file), str(downloads))
    assert sent == [str(downloads / 'dup.pdf')]


def test_a_download_inside_a_repo_is_not_its_own_duplicate(tmp_path, monkeypatch):
    repo = git_repo(tmp_path / 'dev/psp', {'ut1-hilos/a.txt': '-', 'inbox/UT1 hilos.pdf': 'only copy'})
    source, dev = str(repo / 'inbox'), str(tmp_path / 'dev')
    entries, _ = classify.make_plan(source, dev, TABLE)
    assert [e['status'] for e in entries] == ['safe']

    # A plan that says so anyway (an old one, or a source reached through a link) deletes nothing
    path = str(repo / 'inbox/UT1 hilos.pdf')
    plan = tmp_path / 'plan.json'
    plan.write_text(json.dumps([{'source': path, 'target': None, 'status': 'duplicate', 'duplicate_of': path}]),
                    encoding='utf-8')
    sent = []
    monkeypatch.setattr(classify, 'recycle_command', lambda p: ([], None))
    monkeypatch.setattr(classify, 'to_recycle_bin', sent.append)
    classify.trash(str(plan), source)
    assert sent == []


@pytest.mark.parametrize('stderr, expected', [
    ('El proceso no tiene acceso: está en uso\r\nsegunda línea'.encode(), 'El proceso no tiene acceso: está en uso'),
    # a Spanish Windows console in cp850: 'ó' is the byte 0xa2, not valid UTF-8, and must not crash
    ('Excepción al llamar'.encode('cp850'), 'Excepci�n al llamar'),
])
def test_to_recycle_bin_returns_the_first_line_of_the_error(tmp_path, monkeypatch, stderr, expected):
    locked = tmp_path / 'locked.docx'
    locked.write_bytes(b'x')
    script = f'import sys; sys.stderr.buffer.write({stderr!r}); sys.exit(1)'
    monkeypatch.setattr(classify, 'recycle_command', lambda path: ([sys.executable, '-c', script], None))
    assert classify.to_recycle_bin(str(locked)) == expected
    assert locked.exists()


def test_trash_prints_why_a_file_could_not_go_to_the_bin(world, tmp_path, monkeypatch, capsys):
    dev, downloads = world
    kept = dev / 'psp' / 'ut1-procesos' / 'kept.pdf'
    kept.write_bytes(b'same')
    (downloads / 'dup.pdf').write_bytes(b'same')
    plan_file = tmp_path / 'plan.json'
    plan_file.write_text(json.dumps([{'source': str(downloads / 'dup.pdf'), 'status': 'duplicate',
                                      'duplicate_of': str(kept), 'target': None}]), encoding='utf-8')
    monkeypatch.setattr(classify, 'recycle_command', lambda path: (['fake'], None))
    monkeypatch.setattr(classify, 'to_recycle_bin', lambda path: 'in use by another process')
    classify.trash(str(plan_file), str(downloads))
    assert 'ERROR dup.pdf: could not send it to the Recycle Bin (in use by another process)' in capsys.readouterr().out


def test_a_name_without_latin_letters_is_asked_about_and_its_folder_is_kept(world):
    dev, downloads = world
    unit = downloads / 'ut3 psp'
    (unit / '日本').mkdir(parents=True)
    (unit / '日本語.pdf').write_bytes(b'a')
    (unit / '日本' / 'Tema 1.pdf').write_bytes(b'b')
    plan, _ = plan_of(dev, downloads)
    e = plan['ut3 psp/日本語.pdf']
    assert (e['status'], e['target'], e['repo'], e['unit']) == ('unsure', None, 'psp', 3)
    assert 'Latin' in e['reason']
    assert plan['ut3 psp/日本/Tema 1.pdf']['target'].endswith(os.path.join('apuntes', '日本', 'tema-1.pdf'))


def test_a_numbered_hash_does_not_hide_the_unit(world):
    dev, downloads = world
    (downloads / 'Tema #3 PSP.pdf').write_bytes(b'x')
    plan, _ = plan_of(dev, downloads)
    assert plan['Tema #3 PSP.pdf']['target'].endswith('tema-3-psp.pdf')


def test_cover_of_a_pdf_without_latin_letters_gets_a_name(tmp_path):
    pdf = tmp_path / '日本語.pdf'
    pdf.write_bytes(b'/Filter /DCTDecode >>\nstream\nJPEG\nendstream')
    classify.cover(str(pdf), str(tmp_path / 'out'))
    assert os.listdir(tmp_path / 'out') == ['cover.jpg']


def test_missing_folders_give_a_message_and_only_where_they_matter(world, tmp_path):
    dev, downloads = world
    plan, missing = tmp_path / 'plan.json', tmp_path / 'missing'
    plan.write_text('[]', encoding='utf-8')
    for args in (['--plan', plan, '--source', downloads, '--dev', missing],
                 ['--execute', plan, '--source', downloads, '--dev', missing],
                 ['--plan', plan, '--source', missing, '--dev', dev]):
        r = script('classify.py', *args)
        assert r.returncode == 1 and 'no such folder' in r.stderr and 'Traceback' not in r.stderr
    pdf = tmp_path / 'scan.pdf'
    pdf.write_bytes(b'/DCTDecode >>\nstream\nJPEG\nendstream')
    assert script('classify.py', '--cover', pdf, tmp_path, '--dev', missing).returncode == 0


def test_subjects_match_the_real_folder_and_the_missing_ones_are_listed(world, tmp_path):
    dev, downloads = world
    git_repo(dev / 'Data-Access', {'ut2-jdbc/.keep': ''})
    (downloads / 'UT2 JDBC.pdf').write_bytes(b'x')
    subjects, plan = tmp_path / 'subjects.json', tmp_path / 'plan.json'
    subjects.write_text(json.dumps({'data-access': ['jdbc'], 'psp': ['psp'], 'gone': ['gone']}), encoding='utf-8')
    r = script('classify.py', '--plan', plan, '--source', downloads, '--dev', dev, '--subjects', subjects)
    entry = json.loads(plan.read_text(encoding='utf-8'))[0]
    assert (entry['status'], entry['repo']) == ('safe', 'Data-Access')
    assert entry['target'] == str(dev / 'Data-Access' / 'ut2-jdbc' / 'ut2-jdbc.pdf')
    assert '[missing] gone' in r.stdout and 'data-access' not in r.stdout


def test_two_folders_that_differ_only_in_case_are_not_guessed(monkeypatch):
    monkeypatch.setattr(classify.os, 'listdir', lambda dev: ['PSP', 'Psp', 'DI', 'di'])
    monkeypatch.setattr(classify, 'is_repo', lambda path: True)
    assert classify.real_repos({'psp': ['a'], 'di': ['b']}, 'dev') == ({'psp': ['a'], 'di': ['b']}, ['psp'])


# ---------- archive commands of classify-downloads/SKILL.md ----------

def rar_header(kind, flags, body):
    data = struct.pack('<BHH', kind, flags, 7 + len(body)) + body
    return struct.pack('<H', zlib.crc32(data) & 0xffff) + data


def write_rar(path, name, content):
    """A one-file RAR 4 archive without compression: no free program writes .rar."""
    sizes = struct.pack('<IIBIIBBHI', len(content), len(content), 2, zlib.crc32(content), 0x5a210000, 20, 0x30,
                        len(name), 0x20)
    path.write_bytes(b'Rar!\x1a\x07\x00' + rar_header(0x73, 0, bytes(6))
                     + rar_header(0x74, 0x8000, sizes + name) + content + rar_header(0x7b, 0x4000, b''))


RAR_TOOL = {'Windows': 'C:/Windows/System32/tar.exe', 'Darwin': 'tar'}.get(platform.system(), 'bsdtar')


@pytest.mark.parametrize('kind', ['zip', 'rar'])
def test_archives_are_listed_and_extracted_with_the_commands_of_the_skill(tmp_path, kind):
    archive, bad, folder = tmp_path / f'a b.{kind}', tmp_path / f'bad.{kind}', tmp_path / 'ut3 sge'
    folder.mkdir()
    if kind == 'zip':
        for path, name in ((archive, 'Enunciado Año.pdf'), (bad, '../../out.txt')):
            with zipfile.ZipFile(path, 'w') as z:
                z.writestr(name, 'x')
        command = [sys.executable, '-I', '-X', 'utf8', '-m', 'zipfile']
        listing, extract = [*command, '-l'], [*command, '-e', str(archive), str(folder)]
    else:
        if not shutil.which(RAR_TOOL):
            pytest.skip(f'{RAR_TOOL} is not installed')
        write_rar(archive, b'Enunciado.pdf', b'x')
        write_rar(bad, b'..\\..\\out.txt', b'x')
        listing, extract = [RAR_TOOL, '-tf'], [RAR_TOOL, '-xf', str(archive), '-C', str(folder)]

    def names(path):
        return subprocess.run([*listing, str(path)], check=True, capture_output=True).stdout.decode('utf-8')
    assert 'Enunciado' in names(archive)
    assert '..' in names(bad)  # the listing shows the entry that leaves the folder
    subprocess.run(extract, check=True, capture_output=True)
    assert [p.read_text() for p in folder.iterdir()] == ['x']
