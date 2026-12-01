<div align="center">

# Mapy.com MCP Server

Real maps for AI assistants — find places, plan routes and show them right in the chat.

[![PyPI version](https://img.shields.io/pypi/v/mapy-com-mcp?style=flat-square)](https://pypi.org/project/mapy-com-mcp/)
[![Python versions](https://img.shields.io/pypi/pyversions/mapy-com-mcp?style=flat-square)](https://pypi.org/project/mapy-com-mcp/)
[![CI](https://img.shields.io/github/actions/workflow/status/kostejnv/mapy-com-mcp/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/kostejnv/mapy-com-mcp/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)](https://github.com/kostejnv/mapy-com-mcp/blob/main/LICENSE)

<sub>Unofficial. Not affiliated with, endorsed by, or supported by Seznam.cz a.s., operator of Mapy.com.</sub>

<br>

<table>
  <tr>
    <td align="center">
      <img src="https://raw.githubusercontent.com/kostejnv/mapy-com-mcp/main/docs/images/route-demo.gif" width="280" alt="ChatGPT showing a planned hike on an inline Mapy.com map with an elevation profile">
      <br><sub>Plan a hike</sub>
    </td>
    <td align="center">
      <img src="https://raw.githubusercontent.com/kostejnv/mapy-com-mcp/main/docs/images/places-prague.png" width="280" alt="ChatGPT showing six places in central Prague on an inline Mapy.com map">
      <br><sub>Show places on a map</sub>
    </td>
  </tr>
</table>

</div>

## Why

AI assistants are good at suggesting places and trips, but they guess at anything spatial — distances, walking times, what is near what. This server gives them [Mapy.com](https://mapy.com), the Czech mapping service from Seznam.cz:

- **Real places, not made-up ones.** The assistant looks places up and works with their real coordinates.
- **It checks the map before it answers.** It can look at a map, plan a route with real distance, time and elevation, and find what's nearby.
- **You get a map, not just text.** Places and routes appear on a map right in the chat, one tap away from the full map on Mapy.com.

Mapy.com is especially detailed in the Czech Republic and the surrounding region.

Things to ask:

- *Plan a day hike from Špindlerův Mlýn to Sněžka and back down to Pec.*
- *What's worth seeing around Prague's Old Town Square, and is there a park nearby?*
- *How long is the walk from Prague Castle to Vyšehrad, and how hilly is it?*
- *Find a campsite and a grocery store near Máchovo jezero.*

## Setup

### 1. Get a free API key

Sign in with a Seznam account at the [Mapy.com developer portal](https://developer.mapy.com/account/) and create a project — its first API key is created automatically. The free monthly credits cover everyday use.

### 2. Add it to your AI app

The server runs on your computer — your app starts it for you with `uvx`, so first [install uv](https://docs.astral.sh/uv/getting-started/installation/). It works in desktop apps and coding tools:

| App | Map in the chat |
|---|---|
| Claude Desktop | ✓ |
| ChatGPT desktop app (Codex) | ✓ |
| Claude Code | link to Mapy.com |
| Cursor, VS Code | not tested yet |

Replace `your-key-here` with your API key.

<details>
<summary><b>Claude Desktop</b></summary>

Open **Settings → Developer → Edit Config** and add the server to `claude_desktop_config.json`, then restart Claude:

```json
{
  "mcpServers": {
    "mapy-com": {
      "command": "uvx",
      "args": ["mapy-com-mcp"],
      "env": { "MAPY_API_KEY": "your-key-here" }
    }
  }
}
```

If Claude can't find `uvx`, use its full path from `which uvx` as `command` — apps started from the Dock don't always see your shell's `PATH`.

</details>

<details>
<summary><b>Claude Code</b></summary>

```bash
claude mcp add mapy-com --env MAPY_API_KEY=your-key-here -- uvx mapy-com-mcp
```

</details>

<details>
<summary><b>ChatGPT desktop app (Codex)</b></summary>

Add to `~/.codex/config.toml`, then restart the app:

```toml
[mcp_servers.mapy-com]
command = "uvx"
args = ["mapy-com-mcp"]
env = { MAPY_API_KEY = "your-key-here" }
```

</details>

<details>
<summary><b>Cursor</b></summary>

Add to `~/.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "mapy-com": {
      "command": "uvx",
      "args": ["mapy-com-mcp"],
      "env": { "MAPY_API_KEY": "your-key-here" }
    }
  }
}
```

</details>

<details>
<summary><b>VS Code (Copilot)</b></summary>

Add to `.vscode/mcp.json` in your project; VS Code asks for the key the first time:

```json
{
  "servers": {
    "mapy-com": {
      "type": "stdio",
      "command": "uvx",
      "args": ["mapy-com-mcp"],
      "env": { "MAPY_API_KEY": "${input:mapy-api-key}" }
    }
  },
  "inputs": [
    {
      "type": "promptString",
      "id": "mapy-api-key",
      "description": "Mapy.com API key",
      "password": true
    }
  ]
}
```

</details>

### 3. Try it

Ask: *"Show me Prague Castle and Vyšehrad on a map."*

### Using it in the browser or on your phone?

ChatGPT and Claude on the web and on mobile can only connect to servers on the internet, so they can't start the server on your computer. A hosted version may follow if there's interest; until then you can run it on your own server — see [Self-hosting](https://github.com/kostejnv/mapy-com-mcp/blob/main/docs/self-hosting.md).

## Tools

**For the user** — what they see in the chat:

| Tool | What it does |
|---|---|
| `show_places` | Shows places on a map with numbered markers and an *Open on Mapy.com* button. |
| `show_route` | Shows a route for car, foot or bike with length and time and, on foot or by bike, an elevation profile. |

**For the assistant** — to look things up before it answers:

| Tool | What it does |
|---|---|
| `find_places` | Turns names and addresses into coordinates. |
| `explore_nearby` | Finds places around a point — viewpoints, castles, restaurants, campsites, pharmacies and more — nearest first. |
| `inspect_places` | A map image with a coordinate grid, so the assistant can see how places relate. |
| `plan_route` | Distance, time, elevation and a route map, without showing the user anything. |

The map in the chat and its labels are in English, or in Czech when the assistant asks in Czech. Apps without inline maps get a Mapy.com link instead.

## Good to know

- **Your key stays with you.** It lives in your app's config, and the server only sends it to `api.mapy.com`.
- **Costs.** Requests to the Mapy.com API use your key's free monthly credits, which cover personal use; see the [developer portal](https://developer.mapy.com/account/) for current limits.
- **No key, no map.** Without a key the server still starts, and every tool explains how to get one.

## Development

```bash
uv sync                      # install dependencies
uv run pre-commit install    # git hooks (one-time)
make test                    # run the tests
make lint                    # ruff and pre-commit hooks
```

See [CONTRIBUTING.md](https://github.com/kostejnv/mapy-com-mcp/blob/main/CONTRIBUTING.md); guidelines for AI coding agents are in [AGENTS.md](https://github.com/kostejnv/mapy-com-mcp/blob/main/AGENTS.md).

## License

MIT — see [LICENSE](https://github.com/kostejnv/mapy-com-mcp/blob/main/LICENSE). Map data and the Mapy.com logo © Seznam.cz a.s.
