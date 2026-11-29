# Self-hosting

By default, mapy-com-mcp runs on your computer and your AI app starts it for you. ChatGPT and Claude on the web and on mobile can't do that: they only connect to MCP servers on the internet, over HTTPS. To use the server there, run it on a machine of your own and put it behind HTTPS.

> [!IMPORTANT]
> The server has no authentication of its own, and every request spends the credits of your Mapy.com API key. Keep its address private and restrict who can reach it before you connect it to anything.

## 1. Run the server over HTTP

With Docker:

```bash
git clone https://github.com/kostejnv/mapy-com-mcp.git && cd mapy-com-mcp
docker build -t mapy-com-mcp .
docker run -d --name mapy-com-mcp --restart unless-stopped \
  -e MAPY_API_KEY=your-key-here -p 127.0.0.1:8000:8000 mapy-com-mcp
```

Or without Docker:

```bash
MAPY_API_KEY=your-key-here uvx mapy-com-mcp --transport http
```

Either way the MCP endpoint is `http://127.0.0.1:8000/mcp`. The server binds to `127.0.0.1:8000` unless you pass `--host` and `--port`; the Docker image binds to `0.0.0.0:8000` inside the container.

## 2. Put it behind HTTPS

Use a reverse proxy that provides a TLS certificate. With [Caddy](https://caddyserver.com), which gets certificates automatically, a minimal `Caddyfile` is:

```
mcp.example.com {
	reverse_proxy 127.0.0.1:8000
}
```

The server is then reachable at `https://mcp.example.com/mcp`. Add whatever access control fits your setup at the proxy.

## 3. Connect your app

- **ChatGPT:** enable developer mode in the settings, then add a connector with your server's URL. ChatGPT connectors support no authentication or OAuth, not a static API key or header.
- **Claude:** **Settings → Connectors → Add custom connector**, with your server's URL.

Add the connector on the web; the mobile apps of the same account should pick it up.

## Updating

Pull a newer release of the repository, then rebuild and restart:

```bash
git fetch --tags && git checkout mapy-com-mcp-v<version>
docker build -t mapy-com-mcp . && docker rm -f mapy-com-mcp
docker run -d --name mapy-com-mcp --restart unless-stopped \
  -e MAPY_API_KEY=your-key-here -p 127.0.0.1:8000:8000 mapy-com-mcp
```
