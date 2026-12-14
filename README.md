<picture><source media="(prefers-color-scheme: dark)" srcset="assets/living/hero-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/living/hero-light.svg"><img src="assets/living/hero-dark.svg" alt="catto. — animated seasonal GitHub mark" width="100%"></picture>

### Currently building

<a href="https://github.com/fuckcatto/nothing"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/nothing-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/portfolio/nothing-light.svg"><img src="assets/portfolio/nothing-dark.svg" alt="nothing. — Make it something." width="100%"></picture></a>

<p align="center"><a href="https://github.com/fuckcatto/resona"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/resona-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/portfolio/resona-light.svg"><img src="assets/portfolio/resona-dark.svg" alt="Resona" width="49%"></picture></a> <a href="https://github.com/fuckcatto/Frame-ascii"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/frame-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/portfolio/frame-light.svg"><img src="assets/portfolio/frame-dark.svg" alt="frame/" width="49%"></picture></a></p>

<p align="center"><a href="https://github.com/fuckcatto/nothing/releases"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/living/release-nothing-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/living/release-nothing-light.svg"><img src="assets/living/release-nothing-dark.svg" alt="Nothing. release status" width="32%"></picture></a> <a href="https://github.com/fuckcatto/resona/releases"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/living/release-resona-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/living/release-resona-light.svg"><img src="assets/living/release-resona-dark.svg" alt="Resona release status" width="32%"></picture></a> <a href="https://github.com/fuckcatto/Frame-ascii/releases"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/living/release-Frame-ascii-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/living/release-Frame-ascii-light.svg"><img src="assets/living/release-Frame-ascii-dark.svg" alt="Frame/ release status" width="32%"></picture></a></p>

### Activity

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/hub-stat-repos-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/hub-stat-repos-light.svg"><img src="assets/hub-stat-repos-dark.svg" alt="Public repositories" width="24%"></picture> <picture><source media="(prefers-color-scheme: dark)" srcset="assets/hub-stat-commits-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/hub-stat-commits-light.svg"><img src="assets/hub-stat-commits-dark.svg" alt="Sampled commits" width="24%"></picture> <picture><source media="(prefers-color-scheme: dark)" srcset="assets/hub-stat-days-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/hub-stat-days-light.svg"><img src="assets/hub-stat-days-dark.svg" alt="Active sample days" width="24%"></picture> <picture><source media="(prefers-color-scheme: dark)" srcset="assets/hub-stat-stars-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/hub-stat-stars-light.svg"><img src="assets/hub-stat-stars-dark.svg" alt="Stars in sample" width="24%"></picture></p>

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/hub-activity-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/hub-activity-light.svg"><img src="assets/hub-activity-dark.svg" alt="52-week sampled public repository activity; not official contribution totals" width="100%"></picture>

<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/living/languages-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/living/languages-light.svg"><img src="assets/living/languages-dark.svg" alt="Languages by sampled repository" width="45%"></picture></p>

### Development replay

<!-- living:begin -->
<details class="commit-entry"><summary><strong>Resona</strong> · <code>12-14</code> · Publish separate experimental audio beta for Studio feedback</summary>
<div class="commit-body">
<p><strong>Code changes</strong> · <code>09024a8</code> · 8 changed files · <code>+467 / −0</code></p>
<table><thead><tr><th align="left">Most changed files</th><th align="right">Added</th><th align="right">Removed</th></tr></thead><tbody><tr><td><code>beta/engine.js</code></td><td align="right">+437</td><td align="right">−0</td></tr><tr><td><code>beta/app.js</code></td><td align="right">+16</td><td align="right">−0</td></tr><tr><td><code>beta/index.html</code></td><td align="right">+10</td><td align="right">−0</td></tr></tbody></table>
<details class="diff-entry"><summary>Code excerpt · beta/engine.js</summary><pre><code>+const _$0 = 22050, _$1 = 44, _$2 = 8800, _$3 = 2 * Math.PI;
+const _$4 = () =&gt; { };
+const _$5 = () =&gt; Promise.resolve();
+let _$6, _$7, _$8;
+async function _$9() {</code></pre></details>
<p><a href="https://github.com/fuckcatto/resona/commit/09024a85e4a9dad1046215a4c33a6b0caa156fb6">View full commit ↗</a></p>
</div></details>

<details class="commit-entry"><summary><strong>Resona</strong> · <code>12-14</code> · Ship minimal Resona interface with in-place conversion and playback</summary>
<div class="commit-body">
<p><strong>Code changes</strong> · <code>3b7bad8</code> · 4 changed files · <code>+13 / −22</code></p>
<table><thead><tr><th align="left">Most changed files</th><th align="right">Added</th><th align="right">Removed</th></tr></thead><tbody><tr><td><code>index.html</code></td><td align="right">+9</td><td align="right">−5</td></tr><tr><td><code>convert.html</code></td><td align="right">+1</td><td align="right">−10</td></tr><tr><td><code>style.css</code></td><td align="right">+2</td><td align="right">−6</td></tr></tbody></table>
<details class="diff-entry"><summary>Code excerpt · convert.html</summary><pre><code>-&lt;!doctype html&gt;
-&lt;main&gt;&lt;div class=&quot;heading&quot;&gt;&lt;h1&gt;Convert audio&lt;span&gt;.&lt;/span&gt;&lt;/h1&gt;&lt;/div&gt;</code></pre></details>
<p><a href="https://github.com/fuckcatto/resona/commit/3b7bad86df22872d07d8c9539799da7e82fe812d">View full commit ↗</a></p>
</div></details>

<details class="commit-entry"><summary><strong>frame/</strong> · <code>11-24</code> · Document Studio IV and browser smoke-test procedure</summary>
<div class="commit-body">
<p><strong>Code changes</strong> · <code>32bb6a8</code> · 1 changed files · <code>+11 / −2</code></p>
<table><thead><tr><th align="left">Most changed files</th><th align="right">Added</th><th align="right">Removed</th></tr></thead><tbody><tr><td><code>README.md</code></td><td align="right">+11</td><td align="right">−2</td></tr></tbody></table>
<details class="diff-entry"><summary>Code excerpt · README.md</summary><pre><code>-# frame/ studio
+# frame/ studio IV
+## Studio IV
+| MP4 / WebM | — | Real-time recording, browser dependent |</code></pre></details>
<p><a href="https://github.com/fuckcatto/Frame-ascii/commit/32bb6a872ecf7a39a09a8574c8c24930282e55e5">View full commit ↗</a></p>
</div></details>
<!-- living:end -->

<h3>Music <a href="https://open.spotify.com/user/31elix3svv4vohmikr6ipavnfq4y"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/music-spotify-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/portfolio/music-spotify-light.svg"><img src="assets/portfolio/music-spotify-dark.svg" alt="Spotify" width="80" align="right"></picture></a></h3>

<p align="center"><a href="https://open.spotify.com/artist/2jl4qd6UbzeCmImT4nWbtA"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/artist-0-dark.png"><source media="(prefers-color-scheme: light)" srcset="assets/portfolio/artist-0-light.png"><img src="assets/portfolio/artist-0-dark.png" alt="Nettspend" width="32%"></picture></a> <a href="https://open.spotify.com/artist/0uj6QiPsPfK8ywLC7uwBE1"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/artist-1-dark.png"><source media="(prefers-color-scheme: light)" srcset="assets/portfolio/artist-1-light.png"><img src="assets/portfolio/artist-1-dark.png" alt="OsamaSon" width="32%"></picture></a> <a href="https://open.spotify.com/artist/0qc4BFxcwRFZfevTck4fOi"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/artist-2-dark.png"><source media="(prefers-color-scheme: light)" srcset="assets/portfolio/artist-2-light.png"><img src="assets/portfolio/artist-2-dark.png" alt="fakemink" width="32%"></picture></a></p>

<p><sub><a href="music.md">Music player</a> · available in the HTML profile.</sub></p>

<p align="center"><a href="PROJECTS.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/portfolio/link-repos-dark.svg"><source media="(prefers-color-scheme: light)" srcset="assets/portfolio/link-repos-light.svg"><img src="assets/portfolio/link-repos-dark.svg" alt="All repositories" width="48%"></picture></a></p>
