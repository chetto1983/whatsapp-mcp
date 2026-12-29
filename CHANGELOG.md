# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.4.1](https://github.com/chetto1983/whatsapp-mcp/compare/v0.4.0...v0.4.1) (2026-12-29)


### Bug Fixes

* **deps:** bump mcp ([#33](https://github.com/chetto1983/whatsapp-mcp/issues/33)) ([e5a5762](https://github.com/chetto1983/whatsapp-mcp/commit/e5a57629722fbfa3e6e39c3e9be48bd1184b5a47))

## [0.4.0](https://github.com/chetto1983/whatsapp-mcp/compare/v0.3.6...v0.4.0) (2026-12-23)


### Features

* **mcp:** declare what each tool does, and report a failed send as an error ([d3391be](https://github.com/chetto1983/whatsapp-mcp/commit/d3391be7dcc572dfa91aac381b619ff7500e71de))


### Bug Fixes

* **bridge:** say whether a send that failed can have gone out ([374af55](https://github.com/chetto1983/whatsapp-mcp/commit/374af55a9ae5c5825f9ecb0f24b45ee19cc6408d))
* stop a send at its time limit, and keep its errors out of the log ([1c2a8af](https://github.com/chetto1983/whatsapp-mcp/commit/1c2a8af8731b111a47031264937682ea70a9805b))

## [0.3.6](https://github.com/chetto1983/whatsapp-mcp/compare/v0.3.5...v0.3.6) (2026-12-21)


### Bug Fixes

* **deps:** update the bridge to whatsmeow a05cc9d and current Go modules ([#28](https://github.com/chetto1983/whatsapp-mcp/issues/28)) ([55852f4](https://github.com/chetto1983/whatsapp-mcp/commit/55852f487f04a9fa9a638a487a561ead6e220d7a))
* **deps:** update the MCP server's lock to mcp 2.4.0 ([#29](https://github.com/chetto1983/whatsapp-mcp/issues/29)) ([a3f1b95](https://github.com/chetto1983/whatsapp-mcp/commit/a3f1b9562c9cca695a86e6fe53a184c7bce3ac24))

## [0.3.5](https://github.com/chetto1983/whatsapp-mcp/compare/v0.3.4...v0.3.5) (2026-12-21)


### Bug Fixes

* **deps:** build the bridge with Go 1.27.5 and golang.org/x/net v0.65.0 ([#26](https://github.com/chetto1983/whatsapp-mcp/issues/26)) ([5c8b638](https://github.com/chetto1983/whatsapp-mcp/commit/5c8b638c3ffcd3554265c0565ce66a3f4498975c))

## [0.3.4](https://github.com/chetto1983/whatsapp-mcp/compare/v0.3.3...v0.3.4) (2026-12-09)


### Bug Fixes

* **deps:** update whatsmeow to 2e60410 ([4b2344d](https://github.com/chetto1983/whatsapp-mcp/commit/4b2344d0be061231dda560510e2f38f66126dc27))
* **deps:** update whatsmeow to 2e60410 ([739b489](https://github.com/chetto1983/whatsapp-mcp/commit/739b4891ad28cebda37ab1c13bcf9989fe255869))

## [0.3.3](https://github.com/chetto1983/whatsapp-mcp/compare/v0.3.2...v0.3.3) (2026-12-01)


### Bug Fixes

* **gateway:** keep every paired tenant's bridge running ([dffa3c0](https://github.com/chetto1983/whatsapp-mcp/commit/dffa3c05d7d09575719c7315b3ad6bec65443b63))
* **gateway:** keep every paired tenant's bridge running ([6495a83](https://github.com/chetto1983/whatsapp-mcp/commit/6495a83b84c54dca1c5dc59e4dd731878bf30c3a))

## [0.3.2](https://github.com/chetto1983/whatsapp-mcp/compare/v0.3.1...v0.3.2) (2026-12-01)


### Bug Fixes

* **deps:** update whatsmeow to f669d7f ([e117077](https://github.com/chetto1983/whatsapp-mcp/commit/e1170779f8e10526972ab42bf5fb03c2210261fa))
* **deps:** update whatsmeow to f669d7f ([fa4daab](https://github.com/chetto1983/whatsapp-mcp/commit/fa4daab6c0e0aeea078f9ecfa063028fc343a40c))

## [0.3.1](https://github.com/chetto1983/whatsapp-mcp/compare/v0.3.0...v0.3.1) (2026-11-30)


### Miscellaneous Chores

* **deps:** let dependency bumps cut a release, and release today's as 0.3.1 ([39964c8](https://github.com/chetto1983/whatsapp-mcp/commit/39964c80c8801e07efe643d6d6792639a0fd52ba))

## [0.3.0](https://github.com/chetto1983/whatsapp-mcp/compare/v0.2.1...v0.3.0) (2026-11-10)


### Features

* isolate WhatsApp MCP by Aura identity ([0162170](https://github.com/chetto1983/whatsapp-mcp/commit/0162170940cfc9f0c1944c42d8365f352c71e0a6))
* **media:** download_media links the file as whatsapp-media:// ([e3517d3](https://github.com/chetto1983/whatsapp-mcp/commit/e3517d349159d5043e14f1ce3398a23037cf5de7))
* **media:** name and type a received file from its row and its bytes ([80ec41b](https://github.com/chetto1983/whatsapp-mcp/commit/80ec41bce793964e08a343f653846a07eed54a46))
* **oauth:** trust more than one authorization server, key tenants on (iss, sub) ([081da94](https://github.com/chetto1983/whatsapp-mcp/commit/081da9403645270a3f7a1b6e73290401e6694b52))


### Bug Fixes

* **bridge:** an unpaired logout starts a fresh pairing ([d93de6b](https://github.com/chetto1983/whatsapp-mcp/commit/d93de6b1d4c613bc8a0c559b65c8e7809cae27e2))
* **bridge:** bump golang.org/x/net to v0.62.0 ([641b61e](https://github.com/chetto1983/whatsapp-mcp/commit/641b61e51d14ba890152ee7328f0492ab5ae473d))
* **bridge:** download channel media, which WhatsApp sends unencrypted ([98b8d64](https://github.com/chetto1983/whatsapp-mcp/commit/98b8d64042be543b041384d0ffc503adffbe2ac7))
* **bridge:** stop waiting on a QR channel whatsmeow left open ([1faab9c](https://github.com/chetto1983/whatsapp-mcp/commit/1faab9c8dcd5849bd3fef55a146c7ae391c50fba))
* close the 2026-11-09 security scan findings (x/net, apt, zlib) ([0646479](https://github.com/chetto1983/whatsapp-mcp/commit/06464793027458786875c32c500f2745ec92a111))
* **deps:** build the bridge with Go 1.27.3 and golang.org/x/net v0.60.0 ([5f52373](https://github.com/chetto1983/whatsapp-mcp/commit/5f52373d693c1623f89b133e142b22fae0633ef9))
* **deps:** patch Go and Python advisories, update whatsmeow to b2b1e71 ([c20d77e](https://github.com/chetto1983/whatsapp-mcp/commit/c20d77ef72e0fdadddf5e26ab3b158b44594c453))
* **deps:** update certifi and opentelemetry-api past two advisories ([5dd44c0](https://github.com/chetto1983/whatsapp-mcp/commit/5dd44c0251a9c87828ebea0dd823f0028f8814d1))
* **deps:** update uv to 0.13.5 and the image's setuptools to 84.2.1 ([8759377](https://github.com/chetto1983/whatsapp-mcp/commit/875937787e36dd0a056e2b99a8d8fd2e5575553e))
* **deps:** update uv to 0.13.5 and the image's setuptools to 84.2.1 ([bab8940](https://github.com/chetto1983/whatsapp-mcp/commit/bab894000307b37846239aa637b9e257e650f502))
* **deps:** update whatsmeow to b2b1e71 (2026-10-17) ([f1212b5](https://github.com/chetto1983/whatsapp-mcp/commit/f1212b52d6581f580020c22eaada4873880fda3a))
* **deps:** update whatsmeow to f16f9ca (2026-10-14) ([215b010](https://github.com/chetto1983/whatsapp-mcp/commit/215b0107e8bdcfcddf01d74c13abc6a24c37b10b))
* **docker:** name APT_WEEK in the apt layer's command ([047014c](https://github.com/chetto1983/whatsapp-mcp/commit/047014cc5fa9b47e5acef3797f7bfb14d34ba6b6))
* **docker:** upgrade the runtime layer's packages once a week ([05a2b37](https://github.com/chetto1983/whatsapp-mcp/commit/05a2b37b5798870169ad4f25356445da4778b902))
* **gateway:** bring each bridge's output into the container log ([a25b632](https://github.com/chetto1983/whatsapp-mcp/commit/a25b632bb3885a4d3b8dd87dab5f549d713dd060))
* isolate OAuth MCP tenants by token subject ([a463da5](https://github.com/chetto1983/whatsapp-mcp/commit/a463da57dd7afd243b2db8827dd26891b661df7e))
* **media:** name a Markdown document's type ([1ec0233](https://github.com/chetto1983/whatsapp-mcp/commit/1ec0233145b5ede7da1b68c315775087e44837ba))
* **media:** name compressed and nameless documents by what they are, and bound the read ([3f5d2ed](https://github.com/chetto1983/whatsapp-mcp/commit/3f5d2ed9794834243f074f53a716fb9441351ca7))
* **oauth:** let one server answer to every name it is reachable under ([6aaa87d](https://github.com/chetto1983/whatsapp-mcp/commit/6aaa87d4b72ff54bc9c51987f247f5eea777498f))


### Documentation

* **media:** say where the bridge stores the file ([f3571df](https://github.com/chetto1983/whatsapp-mcp/commit/f3571df8ee6dbecf2bb5a82e7c62c4e5c1e4e62f))
* **security:** record the 0.2.1 media path fixes and upstream status ([e0b8345](https://github.com/chetto1983/whatsapp-mcp/commit/e0b83459ebd0a3b870f0823e317081022f1da00f))
* **security:** record the 0.2.1 media path fixes and upstream status ([11023c8](https://github.com/chetto1983/whatsapp-mcp/commit/11023c864da00478fd2219b59370ba4cc03190ab))

## [0.2.1](https://github.com/chetto1983/whatsapp-mcp/compare/v0.2.0...v0.2.1) (2026-08-22)


### Bug Fixes

* **bridge:** confine downloaded media to the store directory ([242a174](https://github.com/chetto1983/whatsapp-mcp/commit/242a174ce28ea035348ddc2af91a43c59b5f9c2f))
* **bridge:** confine downloaded media to the store directory ([dc224ed](https://github.com/chetto1983/whatsapp-mcp/commit/dc224ed179b5f11f876b5e448ef4c3446afb9af9))
* **bridge:** read outbound media through an os.Root ([f4f1ab0](https://github.com/chetto1983/whatsapp-mcp/commit/f4f1ab0cecb19ceb7ad1de8c49b703377251ff9b))
* **bridge:** read outbound media through an os.Root ([2a5118a](https://github.com/chetto1983/whatsapp-mcp/commit/2a5118acbe1840b1624f2ad108502a89509a8e5e))

## [0.2.0](https://github.com/chetto1983/whatsapp-mcp/compare/v0.1.0...v0.2.0) (2026-08-22)


### Features

* move to MCP 2.0.0, serve stateless, and ship two MCP Apps views ([1a656ee](https://github.com/chetto1983/whatsapp-mcp/commit/1a656ee5c70169ade0c9d8def0cd634cf768cbfa))


### Bug Fixes

* advance last_message_time only where a message is stored ([6b56189](https://github.com/chetto1983/whatsapp-mcp/commit/6b56189c1cbc1b15c7f8ff17d6ef766c31656950))

## [0.1.0](https://github.com/chetto1983/whatsapp-mcp/compare/v0.4.1...v0.1.0) (2026-07-01)


### release

* adopt Release Please for automated versioning/changelog ([#15](https://github.com/chetto1983/whatsapp-mcp/issues/15)) ([6d45958](https://github.com/chetto1983/whatsapp-mcp/commit/6d45958139effa3079ff27a9708d400f89ba9ddf))


### Features

* add image media support in webhook forwarding ([#45](https://github.com/chetto1983/whatsapp-mcp/issues/45)) ([c5f409c](https://github.com/chetto1983/whatsapp-mcp/commit/c5f409c78da8b7029b418e2fa428316dad7f970b))
* **bridge:** --full-history-pair flag to request full history at pair time ([#37](https://github.com/chetto1983/whatsapp-mcp/issues/37)) ([2358dd5](https://github.com/chetto1983/whatsapp-mcp/commit/2358dd5cf8cda17110076446c73637eab23bc7c3))
* **bridge:** add macOS launchd installer ([#116](https://github.com/chetto1983/whatsapp-mcp/issues/116)) ([9b2cb8a](https://github.com/chetto1983/whatsapp-mcp/commit/9b2cb8ad3e9e1742fc6ac4714ceb5c4a72fb74e3))
* **bridge:** add support for stickers ([#110](https://github.com/chetto1983/whatsapp-mcp/issues/110)) ([f7f475c](https://github.com/chetto1983/whatsapp-mcp/commit/f7f475c8ace0d991bea82bea3c75fa4772ae193c))
* **bridge:** capture incoming WhatsApp call events ([#39](https://github.com/chetto1983/whatsapp-mcp/issues/39)) ([197a0c9](https://github.com/chetto1983/whatsapp-mcp/commit/197a0c9de304b762db3e3a7fb98d9dd4ce510f74))
* **bridge:** forward reaction webhook events ([#129](https://github.com/chetto1983/whatsapp-mcp/issues/129)) ([22a03c2](https://github.com/chetto1983/whatsapp-mcp/commit/22a03c271ce4f1db19a4c9ff0a46a5770ce7cdff))
* capture inbound reactions and add /api/react endpoint ([#108](https://github.com/chetto1983/whatsapp-mcp/issues/108)) ([a7dc663](https://github.com/chetto1983/whatsapp-mcp/commit/a7dc663f1ef9c0bb8044304abaf6f1dbee857059)), closes [#106](https://github.com/chetto1983/whatsapp-mcp/issues/106)
* fuse aura sidecar with verygoodplugins base ([18a7ab9](https://github.com/chetto1983/whatsapp-mcp/commit/18a7ab98b3dacf44268aa65c236f696bf84ef688))
* **mcp:** support http and sse transports via env var ([#112](https://github.com/chetto1983/whatsapp-mcp/issues/112)) ([0a9ba2b](https://github.com/chetto1983/whatsapp-mcp/commit/0a9ba2b1f1325b805a6c6b3dac6f0e384aae04ae))
* persist inbound quoted_message_id and add reply support to /api/send ([#109](https://github.com/chetto1983/whatsapp-mcp/issues/109)) ([f72d352](https://github.com/chetto1983/whatsapp-mcp/commit/f72d35220153dcd8b1fc2dfc645447cf0796271c)), closes [#107](https://github.com/chetto1983/whatsapp-mcp/issues/107)


### Bug Fixes

* allow compose host for whatsapp mcp ([0a7b743](https://github.com/chetto1983/whatsapp-mcp/commit/0a7b743734e865d92a69eefc0efef2befbd32033))
* **bridge:** auto-download runs after StoreMessage to avoid lookup race ([#41](https://github.com/chetto1983/whatsapp-mcp/issues/41)) ([0c267f5](https://github.com/chetto1983/whatsapp-mcp/commit/0c267f5f0834138f54d7e2d731ffbd8f8deb5929))
* **bridge:** bump whatsmeow so WhatsApp accepts new device pairing ([#128](https://github.com/chetto1983/whatsapp-mcp/issues/128)) ([715be9d](https://github.com/chetto1983/whatsapp-mcp/commit/715be9dcfea2edd6d65b59565aa88123a7876353))
* **bridge:** extract text from Template, Button, Interactive, and List messages ([#134](https://github.com/chetto1983/whatsapp-mcp/issues/134)) ([d5db52e](https://github.com/chetto1983/whatsapp-mcp/commit/d5db52e49633e8e3f08bb24c79d00dcebf0ee535))
* **bridge:** fall back to local whatsmeow_contacts for chat name resolution ([#135](https://github.com/chetto1983/whatsapp-mcp/issues/135)) ([37df5b3](https://github.com/chetto1983/whatsapp-mcp/commit/37df5b3d895d0b66104543e1649f26ae0b00f2b8))
* **bridge:** handle ProtocolMessage_REVOKE (delete-for-everyone) events ([#99](https://github.com/chetto1983/whatsapp-mcp/issues/99)) ([7f4ec42](https://github.com/chetto1983/whatsapp-mcp/commit/7f4ec42c455d1716e901b6262a9ff7e3af437b6a))
* **bridge:** handle StreamReplaced event to recover from session conflicts ([#27](https://github.com/chetto1983/whatsapp-mcp/issues/27)) ([0cd6475](https://github.com/chetto1983/whatsapp-mcp/commit/0cd647560705acbbb3d46b236e1e09df7b20ceee))
* **bridge:** include message ID in media filenames to prevent same-second collisions ([#40](https://github.com/chetto1983/whatsapp-mcp/issues/40)) ([1e819c1](https://github.com/chetto1983/whatsapp-mcp/commit/1e819c1d67d7ed087ab3298253f4f987cd3e48e9))
* **bridge:** keep CDN auth tokens in directPath to fix 403 media downloads ([#132](https://github.com/chetto1983/whatsapp-mcp/issues/132)) ([1b67982](https://github.com/chetto1983/whatsapp-mcp/commit/1b67982c3a4e51dfbb802802a859739a76039706))
* **bridge:** log send caller identity ([#96](https://github.com/chetto1983/whatsapp-mcp/issues/96)) ([c81947c](https://github.com/chetto1983/whatsapp-mcp/commit/c81947cbd4235e827637961b7ec53b47725d5a65))
* **bridge:** pass message store when sending messages ([#91](https://github.com/chetto1983/whatsapp-mcp/issues/91)) ([423ada9](https://github.com/chetto1983/whatsapp-mcp/commit/423ada9cd3432fcde79bb388d527a62cd5e8f696))
* **bridge:** resolve [@lid](https://github.com/lid) sender to phone JID in webhook payload ([#56](https://github.com/chetto1983/whatsapp-mcp/issues/56)) ([746fca0](https://github.com/chetto1983/whatsapp-mcp/commit/746fca03297438f12b53ad3df4d33a6200773a05))
* **bridge:** set FileName and detect MIME for document sends ([#95](https://github.com/chetto1983/whatsapp-mcp/issues/95)) ([af18908](https://github.com/chetto1983/whatsapp-mcp/commit/af18908225767213bfedf970feb68f9a9bd79182))
* **bridge:** surface image/video/document captions in extractTextContent ([#42](https://github.com/chetto1983/whatsapp-mcp/issues/42)) ([fbb3f28](https://github.com/chetto1983/whatsapp-mcp/commit/fbb3f283f0296a5f7e4aaf72eec2b99853de41b8))
* bump whatsmeow to latest + persist REST-sent messages for read-back ([6de1dcd](https://github.com/chetto1983/whatsapp-mcp/commit/6de1dcdda7a889d65c8b66718e8de182dc864929))
* **ci:** make dependabot auto-approve non-fatal ([#65](https://github.com/chetto1983/whatsapp-mcp/issues/65)) ([ea0dfb1](https://github.com/chetto1983/whatsapp-mcp/commit/ea0dfb179ac0f68815e5a4b6b96058342590c8bd))
* escape monitor-script shell vars in launchd installer ([#130](https://github.com/chetto1983/whatsapp-mcp/issues/130)) ([c758f5f](https://github.com/chetto1983/whatsapp-mcp/commit/c758f5f3d88a591e116a6af49f41f07965a9c450))
* **mcp:** deduplicate contact chat results ([da543ce](https://github.com/chetto1983/whatsapp-mcp/commit/da543ce14349e5f8f3eb3e8b6ee0df1ce284dac8))
* **mcp:** match messages by both phone number and LID via whatsmeow_lid_map ([#43](https://github.com/chetto1983/whatsapp-mcp/issues/43)) ([04c8755](https://github.com/chetto1983/whatsapp-mcp/commit/04c875568424a125b3e824ba094427f8d899d7c3))
* **mcp:** resolve bare numeric LIDs ([#97](https://github.com/chetto1983/whatsapp-mcp/issues/97)) ([768dafd](https://github.com/chetto1983/whatsapp-mcp/commit/768dafd608bc19a4960691917274e90abfd57a02))
* **mcp:** resolve bridge token from whatsmeow db path ([000b8e7](https://github.com/chetto1983/whatsapp-mcp/commit/000b8e73bea952455180c1914f5e77582568b40a)), closes [#142](https://github.com/chetto1983/whatsapp-mcp/issues/142)
* **mcp:** resolve contacts via whatsmeow store with LID → phone fallback ([#30](https://github.com/chetto1983/whatsapp-mcp/issues/30)) ([b9b0175](https://github.com/chetto1983/whatsapp-mcp/commit/b9b0175e6475d5402feedc190f44758045985992))
* **mcp:** serialize message context result ([ebb1e07](https://github.com/chetto1983/whatsapp-mcp/commit/ebb1e07d8c22ccd62ac1b4dad7b67da7d63c50da))
* pin anyio&lt;4.9 to avoid cancel scope regression ([#44](https://github.com/chetto1983/whatsapp-mcp/issues/44)) ([627db67](https://github.com/chetto1983/whatsapp-mcp/commit/627db6746076108ba4ca370ff3f95420ccbb30ef))
* recreate whatsapp client before relink ([e1a2f7a](https://github.com/chetto1983/whatsapp-mcp/commit/e1a2f7a02395f66529c340dbfdcf791d04335cd4))
* relink whatsapp after logout ([5d77d46](https://github.com/chetto1983/whatsapp-mcp/commit/5d77d460a2ec067560ebc236b931da27116c1e87))
* remove legacy rest server wrapper ([372c7ea](https://github.com/chetto1983/whatsapp-mcp/commit/372c7eab5327888e95ce615bc12ed3db8dc96c93))
* replace deleted whatsapp device on relink ([9cd5ad4](https://github.com/chetto1983/whatsapp-mcp/commit/9cd5ad467afce8cc8ad9f3af9056749049729b64))
* restart sidecar after whatsapp logout ([aabfe82](https://github.com/chetto1983/whatsapp-mcp/commit/aabfe82328625f86027801852418d575b11214ad))
* security hardening for LAN exposure and Unicode search ([#55](https://github.com/chetto1983/whatsapp-mcp/issues/55)) ([8097f39](https://github.com/chetto1983/whatsapp-mcp/commit/8097f39dd4a19edd2ebab52d086704b528019005))
* send and track disappearing-message settings correctly ([#82](https://github.com/chetto1983/whatsapp-mcp/issues/82)) ([b250409](https://github.com/chetto1983/whatsapp-mcp/commit/b25040985b0e72d87d091d83d0bb64ff7d78eba8))
* **server:** list_chats/get_chat error when include_last_message=False ([#79](https://github.com/chetto1983/whatsapp-mcp/issues/79)) ([31e03e6](https://github.com/chetto1983/whatsapp-mcp/commit/31e03e63ddaa5ed2b0037faa7e70cb736addf617))


### Performance Improvements

* **bridge:** index messages(chat_jid) to speed up LID migration ([#144](https://github.com/chetto1983/whatsapp-mcp/issues/144)) ([9c6fa66](https://github.com/chetto1983/whatsapp-mcp/commit/9c6fa6679e990dcceb12fc80d95bfc3cfce4cca1))


### Documentation

* add contributors section and updating instructions to README ([#67](https://github.com/chetto1983/whatsapp-mcp/issues/67)) ([71b0c03](https://github.com/chetto1983/whatsapp-mcp/commit/71b0c03070bb2054f45f202590c84d943cb2e4e6))
* add ROADMAP, AGENTS, CONTRIBUTING, CODEOWNERS, issue/PR templates ([#47](https://github.com/chetto1983/whatsapp-mcp/issues/47)) ([c2e4f5b](https://github.com/chetto1983/whatsapp-mcp/commit/c2e4f5b22cc3de42b4850222d3cc3ebfa4efbd14))
* document WHATSMEOW_DB_PATH env var ([#51](https://github.com/chetto1983/whatsapp-mcp/issues/51)) ([c24d151](https://github.com/chetto1983/whatsapp-mcp/commit/c24d151c9ebe07c052fa1e3a3662c10795747280))
* make AGENTS.md canonical and fix FORWARD_SELF default ([#127](https://github.com/chetto1983/whatsapp-mcp/issues/127)) ([8c92254](https://github.com/chetto1983/whatsapp-mcp/commit/8c9225450ffd06f6db44445fa3007a4796d04839))
* **readme:** add demo video overview ([#122](https://github.com/chetto1983/whatsapp-mcp/issues/122)) ([11672a3](https://github.com/chetto1983/whatsapp-mcp/commit/11672a3407f57060cf5efa720a90c9d165fee462))
* **readme:** document app state recovery ([#117](https://github.com/chetto1983/whatsapp-mcp/issues/117)) ([040f9e1](https://github.com/chetto1983/whatsapp-mcp/commit/040f9e11054fd0d5c1fc9e0ad690111bacca1447))
* update remaining "go run main.go" references to "go run ." ([#50](https://github.com/chetto1983/whatsapp-mcp/issues/50)) ([53e1ca7](https://github.com/chetto1983/whatsapp-mcp/commit/53e1ca7dd2a470fd5f947f22ee667753cf7e6be6))
* Update SECURITY.md with enhanced security policy ([#78](https://github.com/chetto1983/whatsapp-mcp/issues/78)) ([214780f](https://github.com/chetto1983/whatsapp-mcp/commit/214780f3d1cd4c45f04676b37913c1d60b46f445))

## [0.4.1](https://github.com/verygoodplugins/whatsapp-mcp/compare/v0.4.0...v0.4.1) (2026-06-26)


### Bug Fixes

* **mcp:** resolve bridge token from whatsmeow db path ([000b8e7](https://github.com/verygoodplugins/whatsapp-mcp/commit/000b8e73bea952455180c1914f5e77582568b40a)), closes [#142](https://github.com/verygoodplugins/whatsapp-mcp/issues/142)

## [0.4.0](https://github.com/verygoodplugins/whatsapp-mcp/compare/v0.3.0...v0.4.0) (2026-06-26)


### Features

* **bridge:** add support for stickers ([#110](https://github.com/verygoodplugins/whatsapp-mcp/issues/110)) ([f7f475c](https://github.com/verygoodplugins/whatsapp-mcp/commit/f7f475c8ace0d991bea82bea3c75fa4772ae193c))
* **bridge:** forward reaction webhook events ([#129](https://github.com/verygoodplugins/whatsapp-mcp/issues/129)) ([22a03c2](https://github.com/verygoodplugins/whatsapp-mcp/commit/22a03c271ce4f1db19a4c9ff0a46a5770ce7cdff))
* capture inbound reactions and add /api/react endpoint ([#108](https://github.com/verygoodplugins/whatsapp-mcp/issues/108)) ([a7dc663](https://github.com/verygoodplugins/whatsapp-mcp/commit/a7dc663f1ef9c0bb8044304abaf6f1dbee857059)), closes [#106](https://github.com/verygoodplugins/whatsapp-mcp/issues/106)
* **mcp:** support http and sse transports via env var ([#112](https://github.com/verygoodplugins/whatsapp-mcp/issues/112)) ([0a9ba2b](https://github.com/verygoodplugins/whatsapp-mcp/commit/0a9ba2b1f1325b805a6c6b3dac6f0e384aae04ae))


### Bug Fixes

* **bridge:** bump whatsmeow so WhatsApp accepts new device pairing ([#128](https://github.com/verygoodplugins/whatsapp-mcp/issues/128)) ([715be9d](https://github.com/verygoodplugins/whatsapp-mcp/commit/715be9dcfea2edd6d65b59565aa88123a7876353))
* **bridge:** extract text from Template, Button, Interactive, and List messages ([#134](https://github.com/verygoodplugins/whatsapp-mcp/issues/134)) ([d5db52e](https://github.com/verygoodplugins/whatsapp-mcp/commit/d5db52e49633e8e3f08bb24c79d00dcebf0ee535))
* **bridge:** fall back to local whatsmeow_contacts for chat name resolution ([#135](https://github.com/verygoodplugins/whatsapp-mcp/issues/135)) ([37df5b3](https://github.com/verygoodplugins/whatsapp-mcp/commit/37df5b3d895d0b66104543e1649f26ae0b00f2b8))
* **bridge:** keep CDN auth tokens in directPath to fix 403 media downloads ([#132](https://github.com/verygoodplugins/whatsapp-mcp/issues/132)) ([1b67982](https://github.com/verygoodplugins/whatsapp-mcp/commit/1b67982c3a4e51dfbb802802a859739a76039706))
* escape monitor-script shell vars in launchd installer ([#130](https://github.com/verygoodplugins/whatsapp-mcp/issues/130)) ([c758f5f](https://github.com/verygoodplugins/whatsapp-mcp/commit/c758f5f3d88a591e116a6af49f41f07965a9c450))


### Performance Improvements

* **bridge:** index messages(chat_jid) to speed up LID migration ([#144](https://github.com/verygoodplugins/whatsapp-mcp/issues/144)) ([9c6fa66](https://github.com/verygoodplugins/whatsapp-mcp/commit/9c6fa6679e990dcceb12fc80d95bfc3cfce4cca1))


### Documentation

* make AGENTS.md canonical and fix FORWARD_SELF default ([#127](https://github.com/verygoodplugins/whatsapp-mcp/issues/127)) ([8c92254](https://github.com/verygoodplugins/whatsapp-mcp/commit/8c9225450ffd06f6db44445fa3007a4796d04839))
* **readme:** add demo video overview ([#122](https://github.com/verygoodplugins/whatsapp-mcp/issues/122)) ([11672a3](https://github.com/verygoodplugins/whatsapp-mcp/commit/11672a3407f57060cf5efa720a90c9d165fee462))

## [0.3.0](https://github.com/verygoodplugins/whatsapp-mcp/compare/v0.2.1...v0.3.0) (2026-06-03)


### Features

* **bridge:** add macOS launchd installer ([#116](https://github.com/verygoodplugins/whatsapp-mcp/issues/116)) ([9b2cb8a](https://github.com/verygoodplugins/whatsapp-mcp/commit/9b2cb8ad3e9e1742fc6ac4714ceb5c4a72fb74e3))
* persist inbound quoted_message_id and add reply support to /api/send ([#109](https://github.com/verygoodplugins/whatsapp-mcp/issues/109)) ([f72d352](https://github.com/verygoodplugins/whatsapp-mcp/commit/f72d35220153dcd8b1fc2dfc645447cf0796271c)), closes [#107](https://github.com/verygoodplugins/whatsapp-mcp/issues/107)


### Bug Fixes

* **bridge:** handle ProtocolMessage_REVOKE (delete-for-everyone) events ([#99](https://github.com/verygoodplugins/whatsapp-mcp/issues/99)) ([7f4ec42](https://github.com/verygoodplugins/whatsapp-mcp/commit/7f4ec42c455d1716e901b6262a9ff7e3af437b6a))
* **mcp:** deduplicate contact chat results ([da543ce](https://github.com/verygoodplugins/whatsapp-mcp/commit/da543ce14349e5f8f3eb3e8b6ee0df1ce284dac8))
* **mcp:** serialize message context result ([ebb1e07](https://github.com/verygoodplugins/whatsapp-mcp/commit/ebb1e07d8c22ccd62ac1b4dad7b67da7d63c50da))


### Documentation

* **readme:** document app state recovery ([#117](https://github.com/verygoodplugins/whatsapp-mcp/issues/117)) ([040f9e1](https://github.com/verygoodplugins/whatsapp-mcp/commit/040f9e11054fd0d5c1fc9e0ad690111bacca1447))

## [0.2.1](https://github.com/verygoodplugins/whatsapp-mcp/compare/v0.2.0...v0.2.1) (2026-05-14)


### Bug Fixes

* **bridge:** log send caller identity ([#96](https://github.com/verygoodplugins/whatsapp-mcp/issues/96)) ([c81947c](https://github.com/verygoodplugins/whatsapp-mcp/commit/c81947cbd4235e827637961b7ec53b47725d5a65))
* **bridge:** pass message store when sending messages ([#91](https://github.com/verygoodplugins/whatsapp-mcp/issues/91)) ([423ada9](https://github.com/verygoodplugins/whatsapp-mcp/commit/423ada9cd3432fcde79bb388d527a62cd5e8f696))
* **bridge:** set FileName and detect MIME for document sends ([#95](https://github.com/verygoodplugins/whatsapp-mcp/issues/95)) ([af18908](https://github.com/verygoodplugins/whatsapp-mcp/commit/af18908225767213bfedf970feb68f9a9bd79182))
* **ci:** make dependabot auto-approve non-fatal ([#65](https://github.com/verygoodplugins/whatsapp-mcp/issues/65)) ([ea0dfb1](https://github.com/verygoodplugins/whatsapp-mcp/commit/ea0dfb179ac0f68815e5a4b6b96058342590c8bd))
* send and track disappearing-message settings correctly ([#82](https://github.com/verygoodplugins/whatsapp-mcp/issues/82)) ([b250409](https://github.com/verygoodplugins/whatsapp-mcp/commit/b25040985b0e72d87d091d83d0bb64ff7d78eba8))
* **server:** list_chats/get_chat error when include_last_message=False ([#79](https://github.com/verygoodplugins/whatsapp-mcp/issues/79)) ([31e03e6](https://github.com/verygoodplugins/whatsapp-mcp/commit/31e03e63ddaa5ed2b0037faa7e70cb736addf617))


### Documentation

* add contributors section and updating instructions to README ([#67](https://github.com/verygoodplugins/whatsapp-mcp/issues/67)) ([71b0c03](https://github.com/verygoodplugins/whatsapp-mcp/commit/71b0c03070bb2054f45f202590c84d943cb2e4e6))
* Update SECURITY.md with enhanced security policy ([#78](https://github.com/verygoodplugins/whatsapp-mcp/issues/78)) ([214780f](https://github.com/verygoodplugins/whatsapp-mcp/commit/214780f3d1cd4c45f04676b37913c1d60b46f445))

## [0.2.0](https://github.com/verygoodplugins/whatsapp-mcp/compare/v0.1.0...v0.2.0) (2026-04-22)


### Features

* add image media support in webhook forwarding ([#45](https://github.com/verygoodplugins/whatsapp-mcp/issues/45)) ([c5f409c](https://github.com/verygoodplugins/whatsapp-mcp/commit/c5f409c78da8b7029b418e2fa428316dad7f970b))
* **bridge:** --full-history-pair flag to request full history at pair time ([#37](https://github.com/verygoodplugins/whatsapp-mcp/issues/37)) ([2358dd5](https://github.com/verygoodplugins/whatsapp-mcp/commit/2358dd5cf8cda17110076446c73637eab23bc7c3))
* **bridge:** capture incoming WhatsApp call events ([#39](https://github.com/verygoodplugins/whatsapp-mcp/issues/39)) ([197a0c9](https://github.com/verygoodplugins/whatsapp-mcp/commit/197a0c9de304b762db3e3a7fb98d9dd4ce510f74))


### Bug Fixes

* **bridge:** auto-download runs after StoreMessage to avoid lookup race ([#41](https://github.com/verygoodplugins/whatsapp-mcp/issues/41)) ([0c267f5](https://github.com/verygoodplugins/whatsapp-mcp/commit/0c267f5f0834138f54d7e2d731ffbd8f8deb5929))
* **bridge:** handle StreamReplaced event to recover from session conflicts ([#27](https://github.com/verygoodplugins/whatsapp-mcp/issues/27)) ([0cd6475](https://github.com/verygoodplugins/whatsapp-mcp/commit/0cd647560705acbbb3d46b236e1e09df7b20ceee))
* **bridge:** include message ID in media filenames to prevent same-second collisions ([#40](https://github.com/verygoodplugins/whatsapp-mcp/issues/40)) ([1e819c1](https://github.com/verygoodplugins/whatsapp-mcp/commit/1e819c1d67d7ed087ab3298253f4f987cd3e48e9))
* **bridge:** resolve [@lid](https://github.com/lid) sender to phone JID in webhook payload ([#56](https://github.com/verygoodplugins/whatsapp-mcp/issues/56)) ([746fca0](https://github.com/verygoodplugins/whatsapp-mcp/commit/746fca03297438f12b53ad3df4d33a6200773a05))
* **bridge:** surface image/video/document captions in extractTextContent ([#42](https://github.com/verygoodplugins/whatsapp-mcp/issues/42)) ([fbb3f28](https://github.com/verygoodplugins/whatsapp-mcp/commit/fbb3f283f0296a5f7e4aaf72eec2b99853de41b8))
* **mcp:** match messages by both phone number and LID via whatsmeow_lid_map ([#43](https://github.com/verygoodplugins/whatsapp-mcp/issues/43)) ([04c8755](https://github.com/verygoodplugins/whatsapp-mcp/commit/04c875568424a125b3e824ba094427f8d899d7c3))
* **mcp:** resolve contacts via whatsmeow store with LID → phone fallback ([#30](https://github.com/verygoodplugins/whatsapp-mcp/issues/30)) ([b9b0175](https://github.com/verygoodplugins/whatsapp-mcp/commit/b9b0175e6475d5402feedc190f44758045985992))
* pin `anyio<4.9` to avoid cancel scope regression ([#44](https://github.com/verygoodplugins/whatsapp-mcp/issues/44)) ([627db67](https://github.com/verygoodplugins/whatsapp-mcp/commit/627db6746076108ba4ca370ff3f95420ccbb30ef))
* security hardening for LAN exposure and Unicode search ([#55](https://github.com/verygoodplugins/whatsapp-mcp/issues/55)) ([8097f39](https://github.com/verygoodplugins/whatsapp-mcp/commit/8097f39dd4a19edd2ebab52d086704b528019005))


### Documentation

* add ROADMAP, AGENTS, CONTRIBUTING, CODEOWNERS, issue/PR templates ([#47](https://github.com/verygoodplugins/whatsapp-mcp/issues/47)) ([c2e4f5b](https://github.com/verygoodplugins/whatsapp-mcp/commit/c2e4f5b22cc3de42b4850222d3cc3ebfa4efbd14))
* document WHATSMEOW_DB_PATH env var ([#51](https://github.com/verygoodplugins/whatsapp-mcp/issues/51)) ([c24d151](https://github.com/verygoodplugins/whatsapp-mcp/commit/c24d151c9ebe07c052fa1e3a3662c10795747280))
* update remaining "go run main.go" references to "go run ." ([#50](https://github.com/verygoodplugins/whatsapp-mcp/issues/50)) ([53e1ca7](https://github.com/verygoodplugins/whatsapp-mcp/commit/53e1ca7dd2a470fd5f947f22ee667753cf7e6be6))

## 0.1.0 (2026-03-02)

### Added

**Go Bridge:**

- `/api/typing` endpoint - Send typing indicators to chats
- `/api/health` endpoint - Check WhatsApp connection status
- Webhook system for incoming messages (`webhook.go`)
  - Configurable via `WEBHOOK_URL` environment variable
  - Includes quoted message info (reply context)
  - `FORWARD_SELF` option to include self-sent messages
- Auto-download of media files when messages arrive
- Quoted message extraction (reply-to context: ID, sender, content)
- Connection status checks before API operations
- HTTP server timeouts for stability (read: 30s, write: 60s, idle: 120s)

**Python MCP Server:**

- `get_contact` tool - Resolve phone number to contact name
- `sender_display` field in messages - Shows "Name (phone)" format
- `sender_phone` field - Extracted phone number from JID
- Environment variable configuration (`WHATSAPP_DB_PATH`, `WHATSAPP_API_URL`)
- Test suite with pytest (8 tests)
- `sort_by` parameter for `list_messages` ("newest" or "oldest")
- Increased default limits (20 → 50 messages/chats)
- Maximum limits (500 messages, 200 chats)

**Infrastructure:**

- CI/CD pipeline with GitHub Actions (lint, build, test)
- Release Please workflow for automated release PRs/tags/changelog (`.github/workflows/release-please.yml`)
- Manual fallback release workflow for artifact re-publish (`.github/workflows/release.yml`)
- Version consistency check across `pyproject.toml`, `server.json`, and release tags
- Comprehensive documentation (README, CLAUDE.md)
- Maintainer release playbook (`docs/RELEASING.md`)
- Environment variable examples (`.env.example`)

### Fixed

- Go compilation errors from whatsmeow API changes (added `context.Background()`)
- Media filename consistency - now uses message timestamp instead of download time
- Startup migration now consolidates legacy `@lid` chat/message rows into mapped phone JIDs (`@s.whatsapp.net`) to prevent split chat history
- golangci.yml configuration (removed deprecated linters)
- Python linting issues (185 errors fixed)
- Trailing whitespace in SQL queries

### Changed

- Upgraded whatsmeow to latest version (v0.0.0-20260107124630)
- Upgraded Go linting pipeline to golangci-lint v2 (CI action + v2 config schema)
- Modernized Python type hints (`Optional[str]` → `str | None`)
- Improved docstrings with date format examples
- Media download uses message timestamp for consistent filenames
- Refactored `send_message` to use unified `recipient` parameter
- Adopted Release Please for automated versioning/changelog ([`#15`](https://github.com/verygoodplugins/whatsapp-mcp/issues/15)) ([6d45958](https://github.com/verygoodplugins/whatsapp-mcp/commit/6d45958139effa3079ff27a9708d400f89ba9ddf))

### Removed

- Unused `package.json` from Go bridge (was for wrangler, not needed)
- Compiled binary from git tracking

---

## Fork History

This project is a fork of [lharries/whatsapp-mcp](https://github.com/lharries/whatsapp-mcp), originally created by [Luke Harries](https://github.com/lharries) in 2024.

The original repository was last updated in April 2025. This fork by [Very Good Plugins](https://verygoodplugins.com) continues active development with bug fixes, new features, and MCP registry publication.
