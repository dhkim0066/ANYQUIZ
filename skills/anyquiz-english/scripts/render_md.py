#!/usr/bin/env python3
"""exam.json(v2)을 마크다운 문제지로 렌더링합니다.

사용법:
    python3 render_md.py generated.json [out.md] [--paper-only]
    python3 render_md.py generated.json [tasks.md] --option-tasks

- 머리: 제목, 이름·날짜·점수 줄, 영역별 배점표(sections가 있을 때). 배점이 하나도 없으면 점수 칸과 배점표를 뺍니다.
- 지문·발문의 __밑줄__은 <u>밑줄</u>로, **굵게**는 그대로 냅니다.
- 묶음 안내문은 group_instruction이 있을 때만 찍습니다. 원본이 없는 모드(passage)에서만 기본 문구를 붙입니다.
- 라벨, 배점 표기, 정답지 제목은 language를 따릅니다. 해설 쪽 문구(뜻 인정 안내, 검토 필요 문항)만 explanation_language를 따릅니다.
- 보기 번호는 option_marker를 따릅니다. 언어와 무관합니다.
- numbered_rows인 문항은 줄(빈칸)마다 문항 번호가 붙고, 그만큼 뒤 문항의 번호가 밀립니다.
- type이 other인 문항(지원 범위 밖)이 있으면 맨 위에 번호와 유형 이름을 적은 안내를 붙입니다.
- 유형별 출력은 references/schema.md "유형별 담는 법"을 따릅니다.
  (insertion·irrelevant는 보기 목록을 찍지 않음, 짝짓기는 표, word-bank는 보기 상자 등)
- --paper-only: 정답·해설 없이 문제지만 냅니다. 독립 풀이(검증 단계)에 넘길 때 씁니다.
- --option-tasks: 오답을 따로 다시 쓸 문항의 과제지를 냅니다(생성 단계의 "오답 다시 쓰기"). 문항마다 id, 유형, 발문,
  지문, 정답, 쓸 오답 수, 보기 언어만 있고 지금의 오답은 없습니다. 대상은 reading의 main-idea, title,
  blank-inference, implied-meaning, inference 가운데 보기가 글인 객관식입니다. 대상이 없으면 그렇게 알립니다.

export_docx.py가 이 파일의 build_blocks()를 불러 같은 구조로 DOCX를 만듭니다.
"""
import json
import re
import sys
from pathlib import Path

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8")

MARKERS = {
    "circled": ["①", "②", "③", "④", "⑤"],
    "letter": ["(A)", "(B)", "(C)", "(D)", "(E)"],
    "number": ["(1)", "(2)", "(3)", "(4)", "(5)"],
}
POSITION = {"insertion", "irrelevant"}
MATCH = {"synonym-match", "definition-match"}
BLANK = re.compile(r"_{3,}")

LABELS = {
    "ko": {
        "sheet": "이름: ______________　날짜: ______________　점수: ______ / {}점",
        "sheet0": "이름: ______________　날짜: ______________",
        "score_head": ["영역", "문항", "배점", "합계"],
        "range": "{}~{}번 ({}문항)", "one": "{}번", "span": "{}~{}",
        "each": "각 {}점", "mixed": "문항별 배점 참고", "none": "배점 없음", "total": "합계", "pts": "{}점",
        "pts_item": "[{}점]", "pts_part": "[{}점, 각 {}점]", "pts_each": "[각 {}점]",
        "group": "[{}~{}] 다음 글을 읽고 물음에 답하시오.",
        "bank": "보기",
        "col": {"word": "단어", "pos": "품사", "meaning": "뜻", "example": "예문", "derived": "파생어"},
        "no": "번호", "ans": "답", "blank_head": "뜻",
        "key": "정답 및 해설", "quick": "정답",
        "accept": "뜻이 통하는 다른 표현도 정답으로 인정한다.",
        "choices": "보기", "review": "검토 필요 문항", "review_note": "아래 문항은 검증에서 지적이 남았습니다. 쓰기 전에 직접 확인하세요.", "review_item": "{}번",
        "model": "모범 답안", "scope": "지원 범위 밖 문항",
        "scope_note": "아래 문항은 이 스킬이 지원하는 유형(빈칸·단어집·독해)이 아닙니다. 작성 규칙과 유형별 검사 없이 만들었으니 쓰기 전에 직접 확인하세요.",
    },
    "en": {
        "sheet": "Name: ______________　Date: ______________　Score: ______ / {}",
        "sheet0": "Name: ______________　Date: ______________",
        "score_head": ["Section", "Questions", "Points", "Total"],
        "range": "{}–{} ({} questions)", "one": "{}", "span": "{}–{}",
        "each": "{} each", "mixed": "see each item", "none": "Not scored", "total": "Total", "pts": "{}",
        "pts_item": "[{} points]", "pts_part": "[{} points: {} each]", "pts_each": "[{} points each]",
        "group": "[{}–{}] Read the following passage and answer the questions.",
        "bank": "Word Bank",
        "col": {"word": "Word", "pos": "Part of Speech", "meaning": "Meaning", "example": "Example", "derived": "Related Forms"},
        "no": "No.", "ans": "Answer", "blank_head": "Meaning",
        "key": "Answer Key", "quick": "Answers",
        "accept": "Other wordings with the same meaning are also accepted.",
        "choices": "Choices", "review": "Items to review", "review_note": "These items still had open issues after checking. Please review them before use.", "review_item": "No. {}",
        "model": "Model answer", "scope": "Items outside the supported types",
        "scope_note": "These items are not among the types this skill supports (cloze, vocabulary, reading). They were written without type-specific rules or checks. Please review them before use.",
    },
}


def num(p) -> str:
    return str(int(p)) if float(p).is_integer() else str(p)


def row_count(it: dict) -> int:
    st = it["subtype"]
    if st == "meaning-write":
        return len(it.get("vocab_entries", []))
    if st in MATCH:
        return len(it.get("match_left", []))
    if st == "word-bank":
        return len(BLANK.findall(it.get("passage", "")))
    return 1


def numbering(items: list[dict]) -> dict[int, tuple[int, int]]:
    """문항 id → 문제지에 찍히는 번호 (처음, 끝). 줄마다 번호가 붙는 문항은 줄 수만큼 번호를 차지한다.
    validate_schema.py의 같은 이름 함수와 같아야 한다."""
    out: dict[int, tuple[int, int]] = {}
    n = 1
    for it in items:
        k = max(row_count(it), 1) if it.get("numbered_rows") else 1
        out[it["id"]] = (n, n + k - 1)
        n += k
    return out


def span(lo: int, hi: int, L: dict) -> str:
    return str(lo) if lo == hi else L["span"].format(lo, hi)


def default_labels(n: int, kind: str) -> list[str]:
    if kind == "left":
        return [f"({chr(97 + i)})" for i in range(n)]
    return [f"{i + 1}." for i in range(n)]


def match_labels(it: dict) -> tuple[list[str], list[str]]:
    n = len(it["match_left"])
    # 줄마다 번호가 붙으면 번호가 왼쪽 기호 노릇을 한다. 원본에 기호도 있으면 match_left_labels에 적는다.
    left = it.get("match_left_labels") or ([""] * n if it.get("numbered_rows") else default_labels(n, "left"))
    right = it.get("match_right_labels") or default_labels(len(it["match_right"]), "right")
    return left, right


def points_label(it: dict, L: dict) -> str:
    if not it["points"]:
        return ""
    if it.get("points_per_part"):
        if it.get("numbered_rows"):
            return " " + L["pts_each"].format(num(it["points_per_part"]))
        return " " + L["pts_part"].format(num(it["points"]), num(it["points_per_part"]))
    return " " + L["pts_item"].format(num(it["points"]))


def paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def score_table(exam: dict, L: dict, disp: dict) -> dict:
    by_id = {it["id"]: it for it in exam["items"]}
    rows, total = [], 0
    for s in exam["sections"]:
        its = [by_id[i] for i in range(s["first"], s["last"] + 1) if i in by_id]
        pts: list[float] = []          # 찍히는 번호 하나마다의 배점
        for it in its:
            lo, hi = disp[it["id"]]
            k = hi - lo + 1
            pts += [it.get("points_per_part") or it["points"] / k] * k if k > 1 else [it["points"]]
        ssum = sum(it["points"] for it in its)
        total += ssum
        first, last = disp[its[0]["id"]][0], disp[its[-1]["id"]][1]
        rng = L["one"].format(first) if first == last else L["range"].format(first, last, last - first + 1)
        if its and all(it["subtype"] == "word-list" for it in its):
            rng = "-"  # 단어집은 번호 없이 나온다
        if ssum == 0:
            how = L["none"]
        elif len(set(pts)) == 1 and len(pts) > 1:
            how = L["each"].format(num(pts[0]))
        elif len(pts) == 1:
            how = L["pts"].format(num(pts[0]))
        else:
            how = L["mixed"]
        # 영역 제목의 꼬리(— 1~3번 / 총 50점)는 옆 칸에 따로 찍히므로 배점표에서는 뗀다
        rows.append([s["title"].split(" — ")[0], rng, how, L["pts"].format(num(ssum)) if ssum else "-"])
    rows.append([f"**{L['total']}**", "", "", f"**{L['pts'].format(num(total))}**"])
    return {"k": "table", "head": L["score_head"], "rows": rows}


def answer_text(it: dict, nums: list[str], lo: int = 0) -> str:
    a, st = it.get("answer"), it["subtype"]
    numbered = bool(it.get("numbered_rows"))
    if a is None:
        return ""
    if st == "word-bank":
        return " · ".join(f"{lo + i} {w}" for i, w in enumerate(a)) if numbered else ", ".join(a)
    if st == "open-response":
        return " / ".join(a)
    if st in MATCH:
        ll, rl = match_labels(it)
        return " ".join(f"{(ll[i] or str(lo + i))}–{rl[x].rstrip('.')}" for i, x in enumerate(a))
    if isinstance(a, int) and it.get("options"):
        return nums[a]
    return str(a)


def build_blocks(exam: dict, paper_only: bool = False) -> list[dict]:
    """문제지를 블록 목록으로 만든다. 마크다운과 DOCX가 같은 목록을 쓴다."""
    L = LABELS[exam["language"]]
    K = LABELS[exam.get("explanation_language", exam["language"])]
    nums = MARKERS[exam.get("option_marker", "circled")]
    items = exam["items"]
    disp = numbering(items)
    label = {i: span(lo, hi, L) for i, (lo, hi) in disp.items()}
    total = sum(it["points"] for it in items)
    group_ids: dict[str, list[int]] = {}
    for it in items:
        if it.get("passage_group"):
            group_ids.setdefault(it["passage_group"], []).append(it["id"])
    sec_start = {s["first"]: s for s in exam.get("sections", [])}

    B: list[dict] = []
    outside = [it for it in items if it["type"] == "other"]
    if outside and not paper_only:
        B.append({"k": "quote", "t": f"**{K['scope']}**　{K['scope_note']}\n"
                  + "\n".join(f"- {K['review_item'].format(label[it['id']])}: {it.get('other_label', '')}" for it in outside)})
    if exam.get("review") and not paper_only:
        B.append({"k": "quote", "t": f"**{K['review']}**　{K['review_note']}\n"
                  + "\n".join(f"- {K['review_item'].format(label.get(r['id'], r['id']))}: {r['reason']}" for r in exam["review"])})
    B.append({"k": "title", "t": exam["title"]})
    if exam.get("subtitle"):
        B.append({"k": "p", "t": exam["subtitle"]})
    B.append({"k": "p", "t": L["sheet"].format(num(total)) if total else L["sheet0"]})
    if exam.get("sections") and total:
        B.append(score_table(exam, L, disp))
    B.append({"k": "rule"})

    seen: set[str] = set()
    for it in items:
        st = it["subtype"]
        lo, hi = disp[it["id"]]
        numbered = bool(it.get("numbered_rows"))
        if it["id"] in sec_start:
            s = sec_start[it["id"]]
            B.append({"k": "section", "t": s["title"]})
            if s.get("instruction"):
                B.append({"k": "strong", "t": s["instruction"]})
        g = it.get("passage_group")
        if g and g not in seen:
            seen.add(g)
            ids = group_ids[g]
            # 원본을 본뜨는 format 모드에서는 원본에 없던 안내문을 지어 붙이지 않는다
            lead = it.get("group_instruction") or (
                L["group"].format(disp[ids[0]][0], disp[ids[-1]][1]) if exam.get("mode") != "format" else "")
            if lead:
                B.append({"k": "strong", "t": lead})
            B += [{"k": "p", "t": p} for p in paragraphs(it["passage"])]
            if it.get("footnote"):
                B.append({"k": "note", "t": it["footnote"]})

        stem = it.get("stem", "")
        if st == "word-list":
            head = stem
        elif numbered:
            head = f"[{label[it['id']]}] {stem}".rstrip()
        else:
            head = f"{lo}. {stem}".rstrip()
        if (head + points_label(it, L)).strip():
            B.append({"k": "stem", "t": (head + points_label(it, L)).strip()})
        boxed = st == "open-response" and it.get("given") and it.get("prompt_text")
        if boxed:
            # 서술형: 바꿔 쓸 문장이 먼저, 조건이 뒤. 한 상자에 담는다
            B.append({"k": "quote", "t": it["prompt_text"] + "\n" + it["given"]})
        elif it.get("given"):
            B.append({"k": "quote", "t": it["given"]})
        if it.get("word_bank"):
            B.append({"k": "quote", "t": f"**{L['bank']}**　" + " · ".join(it["word_bank"])})
        if it.get("passage") and not g:
            paras = paragraphs(it["passage"])
            if numbered and st == "word-bank":
                paras = [f"{lo + i}. {p}" for i, p in enumerate(paras)]   # 문장마다 번호
            B += [{"k": "p", "t": p} for p in paras]
            if it.get("footnote"):
                B.append({"k": "note", "t": it["footnote"]})
        if it.get("prompt_text") and not boxed:
            B.append({"k": "p", "t": it["prompt_text"]})
        if st == "open-response":
            B += [{"k": "p", "t": "_" * 60}, {"k": "p", "t": "_" * 60}]   # 답 쓰는 줄
        opts = it.get("options")
        if opts and st not in POSITION:
            inline = all(len(o.split()) <= 3 for o in opts) and sum(len(o) for o in opts) <= 60
            B.append({"k": "opts", "items": [f"{nums[i]} {o}" for i, o in enumerate(opts)], "inline": inline})
        if st in MATCH:
            ll, rl = match_labels(it)
            left, right = it["match_left"], it["match_right"]
            rows = []
            for i in range(max(len(left), len(right))):
                row = [f"{ll[i]} {left[i]}".strip() if i < len(left) else "",
                       "____" if i < len(left) else "",
                       f"{rl[i]} {right[i]}" if i < len(right) else ""]
                rows.append(([lo + i if i < len(left) else ""] if numbered else []) + row)
            head_row = ([L["no"]] if numbered else []) + [L["col"]["word"], L["ans"], L["choices"]]
            B.append({"k": "table", "head": head_row, "rows": rows})
        if st == "meaning-write":
            show_pos = "pos" in (it.get("vocab_columns") or [])
            start = lo if numbered else 1
            rows = [[start + n, e["word"]] + ([e.get("pos", "")] if show_pos else []) + ["____________________"]
                    for n, e in enumerate(it["vocab_entries"])]
            B.append({"k": "table", "rows": rows,
                      "head": [L["no"], L["col"]["word"]] + ([L["col"]["pos"]] if show_pos else []) + [L["blank_head"]]})
        if st == "word-list":
            cols = it["vocab_columns"]
            rows = [[n] + [", ".join(e[c]) if isinstance(e.get(c), list) else e.get(c, "") for c in cols]
                    for n, e in enumerate(it["vocab_entries"], 1)]
            B.append({"k": "table", "head": [L["no"]] + [L["col"][c] for c in cols], "rows": rows})

    if paper_only or all(it["subtype"] == "word-list" for it in items):
        return B  # 단어집뿐이면 정답·해설 쪽이 비므로 붙이지 않는다

    B += [{"k": "break"}, {"k": "title", "t": f"{exam['title']} — {L['key']}"}]
    quick = [f"{disp[it['id']][0]}{answer_text(it, nums)}" for it in items
             if isinstance(it.get("answer"), int) and it.get("options")]
    if quick:
        B.append({"k": "strong", "t": f"{L['quick']}: " + " ".join(quick)})
    for it in items:
        st = it["subtype"]
        lo, hi = disp[it["id"]]
        numbered = bool(it.get("numbered_rows"))
        if st == "word-list":
            continue
        if st == "meaning-write":
            B.append({"k": "p", "t": f"**{label[it['id']]}.** {K['accept']}"})
            start = lo if numbered else 1
            rows = [[start + n, e["word"], e.get("meaning", "")] for n, e in enumerate(it["vocab_entries"])]
            B.append({"k": "table", "head": [K["no"], K["col"]["word"], K["col"]["meaning"]], "rows": rows})
            continue
        if st == "open-response":
            line = f"**{label[it['id']]}. {K['model']}** {answer_text(it, nums)}"
        else:
            line = f"**{label[it['id']]}. {answer_text(it, nums, lo)}**"
        if it.get("explanation"):
            line += f" — {it['explanation']}"
        B.append({"k": "p", "t": line})
        if st in MATCH and isinstance(it.get("answer"), list):
            ll, rl = match_labels(it)
            pairs = [f"{str(lo + i) + ' ' if numbered else ''}{ll[i]} {it['match_left'][i]} ↔ {rl[x]} {it['match_right'][x]}"
                     .replace("  ", " ").strip() for i, x in enumerate(it["answer"])]
            B.append({"k": "bullets", "items": pairs})
        notes = it.get("distractor_notes") or []
        opts = it.get("options")
        if notes and opts and isinstance(it.get("answer"), int):
            wrong = [i for i in range(len(opts)) if i != it["answer"]]
            labels = [opts[i] if st in POSITION else nums[i] for i in wrong]
            if len(notes) == len(wrong):
                B.append({"k": "bullets", "items": [f"{lb} {n}" for lb, n in zip(labels, notes)]})
            else:
                B.append({"k": "bullets", "items": notes})
    return B


UNDERLINE = re.compile(r"(?<!_)__(?!_)(.+?)(?<!_)__(?!_)")


def md_inline(text: str) -> str:
    """__밑줄__ → <u>밑줄</u>. 빈칸(____)은 건드리지 않는다."""
    return UNDERLINE.sub(r"<u>\1</u>", text)


def md_table(head: list, rows: list) -> list[str]:
    out = ["| " + " | ".join(str(h) for h in head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |" for r in rows]
    return out


def to_markdown(blocks: list[dict]) -> str:
    out: list[str] = []
    for b in blocks:
        k = b["k"]
        if k == "title":
            out += [f"# {b['t']}", ""]
        elif k == "section":
            out += [f"## {b['t']}", ""]
        elif k in ("strong", "stem"):
            out += [f"**{md_inline(b['t'])}**", ""]
        elif k == "p":
            out += [md_inline(b["t"]), ""]
        elif k == "note":
            out += [b["t"].replace("*", "\\*"), ""]  # 각주의 별표는 글자 그대로
        elif k == "quote":
            # 줄 끝의 공백 두 칸이 마크다운의 줄바꿈이다. 없으면 여러 줄이 한 문단으로 붙는다
            lines = b["t"].splitlines()
            out += ["> " + md_inline(ln) + ("  " if i < len(lines) - 1 and not ln.lstrip().startswith("- ") else "")
                    for i, ln in enumerate(lines)] + [""]
        elif k == "opts":
            out += ["　".join(md_inline(x) for x in b["items"]), ""] if b["inline"] else [md_inline(x) + "  " for x in b["items"]] + [""]
        elif k == "table":
            out += md_table(b["head"], b["rows"]) + [""]
        elif k == "bullets":
            out += [f"  - {x}" for x in b["items"]] + [""]
        elif k in ("rule", "break"):
            out += ["---", ""]
    return "\n".join(out).rstrip() + "\n"


OPTION_TASK_SUBTYPES = {"main-idea", "title", "blank-inference", "implied-meaning", "inference"}


def option_tasks(exam: dict) -> tuple[str, int]:
    """오답을 따로 다시 쓸 문항의 과제지. (글, 문항 수)를 돌려준다. 지금의 오답은 싣지 않는다."""
    def one_line(text) -> str:
        return re.sub(r"\s+", " ", str(text or "")).strip()

    def stem_of(it: dict) -> str:
        s = one_line(it.get("stem")) or one_line(it.get("group_instruction"))
        if not s:
            for sec in exam.get("sections") or []:
                if sec.get("first", 0) <= it["id"] <= sec.get("last", -1) and sec.get("instruction"):
                    s = one_line(sec["instruction"])
                    break
        return s

    blocks = []
    for it in exam.get("items", []):
        opts, a = it.get("options") or [], it.get("answer")
        if it.get("type") != "reading" or it.get("subtype") not in OPTION_TASK_SUBTYPES:
            continue
        if len(opts) < 3 or isinstance(a, bool) or not isinstance(a, int) or not 0 <= a < len(opts):
            continue
        lang = {"ko": "한국어", "en": "영어"}.get(it.get("option_language"), "정답과 같은 언어")
        b = [f"[문항 {it['id']}]", f"유형: {it['type']}/{it['subtype']}",
             f"발문: {stem_of(it) or '(없음)'}", f"지문: {one_line(it.get('passage')) or '(없음)'}"]
        if it.get("prompt_text"):
            b.append(f"제시문: {one_line(it['prompt_text'])}")
        b += [f"정답: {one_line(opts[a])}", f"쓸 오답 수: {len(opts) - 1}", f"보기 언어: {lang}"]
        blocks.append("\n".join(b))
    return "\n\n".join(blocks) + ("\n" if blocks else ""), len(blocks)


def main() -> int:
    flags = [a for a in sys.argv[1:] if a.startswith("-")]
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not args or "-h" in flags or "--help" in flags:
        print(__doc__)
        return 0 if flags else 1
    try:
        exam = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"읽을 수 없음: {args[0]}: {e}", file=sys.stderr)
        return 1
    if exam.get("schema_version") != 2:
        print("schema_version 2가 아닙니다. references/schema.md를 따라 다시 작성하세요.", file=sys.stderr)
        return 1
    if "--option-tasks" in flags:
        text, count = option_tasks(exam)
        if not count:
            print("오답을 따로 다시 쓸 문항이 없습니다.")
            return 0
        if len(args) >= 2:
            Path(args[1]).write_text(text, encoding="utf-8")
            print(f"저장: {args[1]} (문항 {count}개)")
        else:
            print(text, end="")
        return 0
    md = to_markdown(build_blocks(exam, paper_only="--paper-only" in flags))
    if len(args) >= 2:
        Path(args[1]).write_text(md, encoding="utf-8")
        print(f"저장: {args[1]}")
    else:
        print(md, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
