# Jenner plugins for Claude

This repository is a Claude plugin marketplace from Jenner Analytics. It has one plugin,
**jenner-studio**, with one skill, **jenner-studio-api**.

The skill lets Claude operate Jenner Studio for you through Studio's API. Ask Claude to
build a process flow, add programs and tasks, run them, read the results and tables, or
drive a Studio app, and it does the work through the API rather than by clicking around
the screen.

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

1. Download `jenner-studio-api.zip` from the
   [latest release](https://github.com/JennerAnalytics/claude-plugins/releases/latest).
2. In Claude, go to **Customize › Skills**, press **+**, choose **Upload**, and pick the zip.
3. Turn on code execution in Claude's settings. The skill uses it to call Studio's API.

The uploaded skill also loads in the desktop app's **Code** tab.

### Company-wide

A Team or Enterprise owner can either:

- provision `jenner-studio-api.zip` for the whole organization from the admin settings, or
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
