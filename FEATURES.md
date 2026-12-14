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
