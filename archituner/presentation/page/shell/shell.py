HEAD = r"""<!doctype html>
<meta charset="utf-8">
<title>archituner</title>
<style>
"""


BODY = r"""</style>
<div id="main">
  <nav id="nav"></nav>
  <div id="tree"></div>
  <div id="verdict"></div>
  <div id="shellbar"><span id="reading"></span><span id="legend"></span></div>
  <div id="provenance"></div>
  <div id="ask"></div>
  <div class="hint"></div>
  <div id="cmd"></div>
  <div id="view"></div>
</div>
<div id="detail"><div id="panel-handle" role="separator" aria-orientation="vertical" tabindex="0" aria-label="panel width" title="panel width"></div><div id="panel-head"><h2 id="panel-name">Whole project</h2><button data-close='1' aria-label='close the panel'>✕</button></div><div id="panel-tabs" role="tablist"></div><div id="panel-body"></div></div>
<script>
"""


CLOSE = r"""</script>
"""
