# Changelog

## [1.0.0](https://github.com/kostejnv/mapy-com-mcp/compare/mapy-com-mcp-v0.5.1...mapy-com-mcp-v1.0.0) (2026-12-01)


### Documentation

* rewrite README for the 1.0 release ([#44](https://github.com/kostejnv/mapy-com-mcp/issues/44)) ([9e6ce47](https://github.com/kostejnv/mapy-com-mcp/commit/9e6ce4770758feea0bb1600d64ecd608035f0231))


### Miscellaneous Chores

* **release-please:** release the next version as 1.0.0 ([#46](https://github.com/kostejnv/mapy-com-mcp/issues/46)) ([5454088](https://github.com/kostejnv/mapy-com-mcp/commit/5454088e7b5d90fab6434929cfa14324f7fff4c4))

## [0.5.1](https://github.com/kostejnv/mapy-com-mcp/compare/mapy-com-mcp-v0.5.0...mapy-com-mcp-v0.5.1) (2026-11-29)


### Features

* **tools:** add explore_nearby for places around a point ([#40](https://github.com/kostejnv/mapy-com-mcp/issues/40)) ([f683af3](https://github.com/kostejnv/mapy-com-mcp/commit/f683af3cc3a2dfef1296e1f06f4f66e7951ccd84))

## [0.5.0](https://github.com/kostejnv/mapy-com-mcp/compare/mapy-com-mcp-v0.4.0...mapy-com-mcp-v0.5.0) (2026-11-06)


### ⚠ BREAKING CHANGES

* **tools:** show places and routes inline in MCP Apps clients ([#37](https://github.com/kostejnv/mapy-com-mcp/issues/37))
* require MAPY_API_KEY for every tool ([#35](https://github.com/kostejnv/mapy-com-mcp/issues/35))

### Features

* require MAPY_API_KEY for every tool ([#35](https://github.com/kostejnv/mapy-com-mcp/issues/35)) ([81914aa](https://github.com/kostejnv/mapy-com-mcp/commit/81914aa38530847795a64ecbcd1c9d0eb6c23751))
* **server:** serve over Streamable HTTP and ship a Dockerfile ([#38](https://github.com/kostejnv/mapy-com-mcp/issues/38)) ([c0f638f](https://github.com/kostejnv/mapy-com-mcp/commit/c0f638ffa27ffa31438a944ba7f811080f6e3f00))
* **tools:** add inspect_places and plan_route for the agent ([#36](https://github.com/kostejnv/mapy-com-mcp/issues/36)) ([0e994de](https://github.com/kostejnv/mapy-com-mcp/commit/0e994de5de718195fe1d9eb841bfe5e182a39b16))
* **tools:** show places and routes inline in MCP Apps clients ([#37](https://github.com/kostejnv/mapy-com-mcp/issues/37)) ([db05687](https://github.com/kostejnv/mapy-com-mcp/commit/db056878cfa45bd269a1eb9c9f48df85c88d9024))

## [0.4.0](https://github.com/kostejnv/mapy-com-mcp/compare/mapy-com-mcp-v0.3.0...mapy-com-mcp-v0.4.0) (2026-10-31)


### ⚠ BREAKING CHANGES

* **tools:** replace build_route_url with show_route ([#31](https://github.com/kostejnv/mapy-com-mcp/issues/31))

### Features

* **tools:** replace build_route_url with show_route ([#31](https://github.com/kostejnv/mapy-com-mcp/issues/31)) ([dff2b2b](https://github.com/kostejnv/mapy-com-mcp/commit/dff2b2b37459396cb372577d6c13a6242c018d18))

## [0.3.0](https://github.com/kostejnv/mapy-com-mcp/compare/mapy-com-mcp-v0.2.0...mapy-com-mcp-v0.3.0) (2026-10-30)


### ⚠ BREAKING CHANGES

* **tools:** replace build_points_url with show_places ([#28](https://github.com/kostejnv/mapy-com-mcp/issues/28))

### Features

* **tools:** replace build_points_url with show_places ([#28](https://github.com/kostejnv/mapy-com-mcp/issues/28)) ([a6770a1](https://github.com/kostejnv/mapy-com-mcp/commit/a6770a10ec651c48e9ae4ab6afbbb81c6e7d4000))

## [0.2.0](https://github.com/kostejnv/mapy-com-mcp/compare/mapy-com-mcp-v0.1.0...mapy-com-mcp-v0.2.0) (2026-10-29)


### Features

* **tools:** add find_places geocoding tool ([#16](https://github.com/kostejnv/mapy-com-mcp/issues/16)) ([f478c4c](https://github.com/kostejnv/mapy-com-mcp/commit/f478c4c241954059f3011b7eff1f2ff47994f35a))


### Documentation

* **agents:** main agent decides; surface only rejections ([#17](https://github.com/kostejnv/mapy-com-mcp/issues/17)) ([bd0590f](https://github.com/kostejnv/mapy-com-mcp/commit/bd0590f992fac72b4d18fe86bf7fbbc1698a86d7))
* **agents:** tighten auto-yes list; add JUDGMENT CALL prefix ([#18](https://github.com/kostejnv/mapy-com-mcp/issues/18)) ([d085ac5](https://github.com/kostejnv/mapy-com-mcp/commit/d085ac534a7e604ecdccd56aa613642eef5154c7))

## 0.1.0 (2026-05-09)


### Features

* first running MCP — ping tool + FastMCP wiring ([#4](https://github.com/kostejnv/mapy-com-mcp/issues/4)) ([a5962c4](https://github.com/kostejnv/mapy-com-mcp/commit/a5962c40628852923827e9b2a7131bce374385d0))
* **tools:** add build_points_url and build_route_url ([#13](https://github.com/kostejnv/mapy-com-mcp/issues/13)) ([1bc9ab2](https://github.com/kostejnv/mapy-com-mcp/commit/1bc9ab2e352e85428c1df32151f49a9b633c3f28))


### Documentation

* add AGENTS.md, CLAUDE.md, and test/review sub-agents ([3026816](https://github.com/kostejnv/mapy-com-mcp/commit/3026816464eb42b0e6af8c8dbfffebb2ae4d9854))
* add AGENTS.md, CLAUDE.md, and test/review sub-agents ([640aac7](https://github.com/kostejnv/mapy-com-mcp/commit/640aac7a3478c4bbf4e74fc043e596654f49ecb5))
* add MIT LICENSE and minimal README ([4b393a4](https://github.com/kostejnv/mapy-com-mcp/commit/4b393a409cbe46336a2b307912decef1e8b1f8c6))
* add MIT LICENSE and minimal README ([9bb63b5](https://github.com/kostejnv/mapy-com-mcp/commit/9bb63b5538de7b3fe1ccfc4d618e9f346671a9e7))
* fix PyPI and Python version badges in README ([#6](https://github.com/kostejnv/mapy-com-mcp/issues/6)) ([b9eca95](https://github.com/kostejnv/mapy-com-mcp/commit/b9eca953e4a1b3df9124c9b66db7455625b4a481))
