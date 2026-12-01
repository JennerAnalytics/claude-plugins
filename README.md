# Jenner plugins for Claude

This repository is a Claude plugin marketplace from Jenner Analytics. It has one plugin,
**jenner-studio**, with two skills:

- **jenner-sas** lets Claude do SAS-language work on Jenner for you: write `.sas` (or
  `.jenner`) programs with the 360+ procedures Jenner implements, test them, run them with
  the `jenner` command or in your Jenner Studio, check the results, and present them.
  Claude follows your organization's coding standards where it finds them.
- **jenner-studio-api** lets Claude operate Jenner Studio for you through Studio's API.
  Ask Claude to build a process flow, add programs and tasks, run them, read the results
  and tables, or drive a Studio app, and it does the work through the API rather than by
  clicking around the screen.

The jenner-sas skill needs Jenner installed on the same computer, with `jenner` on the
`PATH`. To let Claude run programs without asking each time, add `Bash(jenner:*)` to the
`allow` list in your Claude Code settings.

To refresh the skill's procedure list after a Jenner release, run
`python3 scripts/update-procs.py` with that release's `jenner` on the `PATH`.
`--check` reports whether the list is out of date.

## Install

### Claude Code

In a Claude Code session:

```
/plugin marketplace add JennerAnalytics/claude-plugins
/plugin install jenner-studio@jenner
```

Or from your shell:

```bash
claude plugin marketplace add JennerAnalytics/claude-plugins
claude plugin install jenner-studio@jenner
```

To get new versions automatically, run `/plugin`, open the **Marketplaces** tab, select
`jenner`, and choose **Enable auto-update**. To update by hand, run
`claude plugin update jenner-studio@jenner`.

### Claude desktop app or claude.ai (no terminal)

1. Download `jenner-sas.zip` and `jenner-studio-api.zip` from the
   [latest release](https://github.com/JennerAnalytics/claude-plugins/releases/latest).
2. In Claude, go to **Customize › Skills**, press **+**, choose **Upload**, and pick each zip.
3. Turn on code execution in Claude's settings. The skills use it to run `jenner` and to
   call Studio's API.

The uploaded skills also load in the desktop app's **Code** tab. jenner-sas runs programs
only where Jenner is installed, so use it in the desktop app's Code tab or in Claude Code.

### Company-wide

A Team or Enterprise owner can either:

- provision `jenner-sas.zip` and `jenner-studio-api.zip` for the whole organization from
  the admin settings, or
- add the marketplace and turn the plugin on for everyone in Claude Code's managed settings:

```json
{
  "extraKnownMarketplaces": {
    "jenner": {
      "source": {
        "source": "github",
        "repo": "JennerAnalytics/claude-plugins"
      },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "jenner-studio@jenner": true
  }
}
```

## What Studio needs

- **Desktop Studio:** in Studio, open **Tools › Options › General** and turn on
  **"Let AI agents on this computer control this Studio"**. It is off by default, and only
  you can turn it on. Turn it off again to stop agents.
- **Databricks or Snowflake:** sign in to the platform as you normally do. Claude reaches
  Studio with your own platform sign-in (a Databricks OAuth token, or a Snowflake
  programmatic access token), so it can do only what you can do.

While Claude works, Studio shows a banner with its name. Press **Stop agent** at any time.
Questions that could lose work, such as deleting or replacing items, stay yours to answer.

## Report a problem

If Claude tells you the API cannot do something you can do in Studio, please report it to
Jenner support with the step it named.

## License

MIT. See [LICENSE](LICENSE).
