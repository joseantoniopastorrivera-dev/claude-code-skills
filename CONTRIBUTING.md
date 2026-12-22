# Contributing to claude-code-skills

Thanks for your interest. This repository is a Claude Code plugin marketplace that publishes the free editions of my skills. The skills are developed privately and released here when they are ready, so most contributions are best made as issues.

## Reporting a problem

If a skill gave wrong or outdated guidance, or did not fit your project, open a [Skill gap](https://github.com/joseantoniopastorrivera-dev/claude-code-skills/issues/new?template=skill-gap.yml) issue. It asks for the affected skill, the relevant excerpt, your project context and what you did instead, which is enough to triage without a long write-up.

For anything else, open a blank issue.

## Before proposing a change

1. **Search first.** Check the plugin table in the [README](README.md) and the open issues and pull requests (`gh pr list --state open`) for the same idea.
2. **Open an issue before a pull request** for a new skill or a change in a skill's behaviour, so the scope is agreed before any work.
3. **Prefer extending an existing skill** over adding a near-duplicate.

## Skill format

- Each skill lives in `plugins/<plugin>/skills/<skill>/SKILL.md`, in kebab case.
- The YAML frontmatter has `name` and `description`. The description says what the skill does, then when to use it ("Use it when …").
- Skills contain no project data: paths, commands and project rules belong in each project's `CLAUDE.md`.
- A change to a skill is tested with and without the skill, so it is clear the skill makes the difference.

## Pull requests

- One change per pull request, from a hyphenated branch without slashes (`fix-skill-description`).
- Conventional commits in English with a body that explains what changes and why (`fix(music-library-organizer): …`).
- Fill in the pull request template: what changes, why, how it was tested and what is out of scope.
- Reviews use severity labels: **Critical** and **Required** block the merge; **Optional**, **Nit** and **FYI** do not.

## License

The skills are free to install and use, and may not be redistributed: see [LICENSE](LICENSE). Paid editions (`<skill>-pro`) have their own licence and stay out of this repository. By contributing, you allow the author to publish and license your contribution as part of these skills.
