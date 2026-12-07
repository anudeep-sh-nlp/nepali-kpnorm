# AMBIGUITIES.md — Human-Review Queue for Linguistic Conflicts

> When two authoritative sources conflict or native-speaker judgment is required, log the exact case here and leave the engine in `suggest`/`abstain` mode.

- *(Open from `docs/DECISIONS.md`)* Confirm default behavior for `--no-linear` on Resolution 13 linear conjuncts (ZWJ/invisible-character impact on search).
- *(Open from `docs/DECISIONS.md`)* Confirm suggestion-only policy for numerals `तिन`, `बिस`, `तिस` (p. 45).
- **RESOLVED 2026-12-07 by D7 (Anudip):** the entry below and the one after it. Remaining open: भाग्यवान (apply, name-capable, not in D7) and suffixed forms.
- **2026-12-07, KP-G20 suffixed forms:** does the final halant stay before a case ending (संसद्मा / संसदमा, परिषद्को / परिषदको)? p.59 gives bare forms only. G20 suggests only for suffixed forms until a source decides.
- **2026-12-07, KP-G20 (p.59), halant on `-वान्`/`-मान्` and tatsama words.** The book lists भाग्यवान, बलवान, आशावान, आस्थावान, गुणवान, धनवान, बुद्धिमान, आयुष्मान, श्रीमान and महान, विद्वान, भगवान, सम्राट, विराट, जगत, शरद together, then says they take no halant when used as personal names (जस्तै: बुद्धिमान प्रधान, जगत छेत्री, शरद छेत्री, बिराट छेत्री). The rules currently set भाग्यवान, बलवान, गुणवान, महान, विद्वान, अर्थात, संसद, परिषद, पश्चात, बृहत to `apply` but धनवान, श्रीमान, बुद्धिमान, भगवान, जगत, शरद, विराट, सम्राट to `suggest`. The split is not stated in the book: all of the first group can also be personal names (e.g. महान, बलवान). Needs a native-speaker/policy decision: either all names-capable forms `suggest`, or a capitalisation/name-context cue. Left as is (no change made).
- **2026-12-07, p.59 `आशावान`, `आस्थावान`, `आयुष्मान`, `भगवत्`, `उपनिषद्`, `पार्षद्`, `संवत्`** are in the book's halant lists and are protected, but have no `wrong` -> `right` rows, so the engine cannot add the halant to the unmarked forms. Decide whether to add them (as `apply` or `suggest`).
