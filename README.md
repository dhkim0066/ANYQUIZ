<a name="english"></a>
<h1 align="center">ANYQUIZ</h1>

<p align="center">
  <b>Turn your own English test paper into a new one in the same format</b><br/>
  An Agent Skill for Claude, for teachers, tutors, and learners<br/>
  <sub>영어 문제지를 넣으면 같은 형식의 새 문제지를 만드는 스킬</sub>
</p>

<p align="center">
  <img alt="version" src="https://img.shields.io/badge/version-0.4.4-2f6feb"/>
  <img alt="license" src="https://img.shields.io/badge/license-MIT-3fb950"/>
  <img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-compatible-8957e5"/>
  <img alt="subject" src="https://img.shields.io/badge/subject-English-f0883e"/>
</p>

<p align="center">
  <b>English</b> · <a href="#한국어">한국어</a>
</p>

<p align="center">
  <a href="#what-it-does">What it does</a> ·
  <a href="#install">Install</a> ·
  <a href="#how-to-use">How to use</a> ·
  <a href="#how-it-works">How it works</a> ·
  <a href="#how-reliable-is-it">Reliability</a> ·
  <a href="#known-limits">Limits</a>
</p>

<p align="center">
  <img src="docs/before-after.png" alt="Left: the original test paper. Right: the new paper generated from it, in the same format." width="900"/>
</p>
<p align="center"><sub>Real output from a test run. Left: the original paper. Right: the paper the skill generated from it.<br/>실제 실행 결과입니다. 왼쪽이 원본, 오른쪽이 스킬이 만든 새 문제지입니다.</sub></p>

---

Give it an English test paper and it writes **a new paper in the same format**. Give it an English passage and it writes **questions on that passage**. It runs in tools that read the [Agent Skills](https://agentskills.io) standard, such as Claude, Claude Code, and Codex.

> [!NOTE]
> Status: 0.4.4. New since 0.4.2: word level is now measured against a curriculum word list bundled with the skill, not by word length, and wrong answer choices are written in a separate pass. What has been measured, and what has not, is under [How reliable is it](#how-reliable-is-it).

## What it does

| Mode | You give | You get |
| :- | :- | :- |
| **`format`** | An English test paper (text PDF or text) | A new paper with the same question types, number of items, level, scoring, and option style, plus an answer key with explanations |
| **`passage`** | An English passage | Questions on that passage, with the passage printed unchanged (default: main idea, detail, inference, title, blank) |
| **`vocab`** | An English text, or a level and a topic | A vocabulary list (word, part of speech, meaning; example sentences on request) |

Three families of question types are supported.

| Family | Types |
| :- | :- |
| Cloze | Single-word blank, choose among (A)(B)(C), fill in from a word box |
| Vocabulary | Word list, write the meaning, synonym matching, definition matching |
| Reading | Main idea and topic, title, blank inference, detail match, reference, implied meaning, inference, sentence order, sentence insertion, irrelevant sentence, summary |

The instructions and explanations follow the language of your original paper, Korean or English. Output is Markdown with the paper and the answer key separated, and a Word (DOCX) file on request.

<p align="center">
  <img src="docs/preview.png" alt="Example output: the paper on the left, the answer key with explanations on the right" width="820"/>
</p>
<p align="center"><sub>Example output exported to Word: the paper, and its answer key with explanations.</sub></p>

## Install

### Claude (web and desktop app)

You do not need to install Python. The scripts run in Claude's own sandbox.

1. Download `ANYQUIZ-x.y.z.zip` from [Releases](https://github.com/dhkim0066/ANYQUIZ/releases). Do not unzip it. The **Code → Download ZIP** button on the repository page is the whole repository and will not upload as a skill.
2. In **Settings > Capabilities**, check that "Code execution and file creation" is on.
3. Open the **Plugins** screen, select **Add**, then **Upload plugin**, and choose the zip.
4. When `anyquiz-english` shows as added, you are done. Start a new chat, attach a paper, and ask.

> [!TIP]
> Step 3 was checked on the Korean interface in November 2026, so the English labels may differ slightly. If your screen is different, look for **Customize > Skills**, then `+` → "Create skill" → "Upload a skill".

<details>
<summary><b>Use it in Claude Code</b></summary>

<br/>

**As a plugin (recommended).** In a Claude Code session, run:

```
/plugin install anyquiz --marketplace dhkim0066/ANYQUIZ
```

Or from your shell:

```bash
claude plugin marketplace add dhkim0066/ANYQUIZ
claude plugin install anyquiz@anyquiz
```

Then install the libraries the scripts use. Claude Code runs them with your own Python.

```bash
pip install -U "pdfplumber>=0.11.9" "pypdf>=6.21.4" jsonschema python-docx
```

In a session, type `/anyquiz:anyquiz-english` or ask in plain words, for example "Make a new paper in the same format as this one." To get a newer version later, run `claude plugin update anyquiz@anyquiz`.

**As a project skill.** If you would rather keep the skill inside one project, clone the repository and link the skill folder from that project.

```bash
git clone https://github.com/dhkim0066/ANYQUIZ.git
pip install -U "pdfplumber>=0.11.9" "pypdf>=6.21.4" jsonschema python-docx
```

```bash
mkdir -p .claude/skills
ln -s /path/to/ANYQUIZ/skills/anyquiz-english .claude/skills/anyquiz-english
```

On Windows, `ln -s` makes a copy instead of a link. Use this in Command Prompt.

```
mkdir .claude\skills
mklink /J .claude\skills\anyquiz-english C:\path\to\ANYQUIZ\skills\anyquiz-english
```

With this method the command is `/anyquiz-english`.

> [!WARNING]
> **The version floors are there for a reason.** Older versions of the PDF library (pdfminer.six, used by pdfplumber) have a flaw that lets a crafted PDF run arbitrary code (CVE-2025-64512). If you installed these libraries earlier, upgrade with the command above, especially before opening PDFs you received from someone else.

</details>

<details>
<summary><b>Use it in Codex</b></summary>

<br/>

Put the skill folder under `.agents/skills/` in your repository. Install the dependencies as for Claude Code.

```bash
mkdir -p .agents/skills
cp -r /path/to/ANYQUIZ/skills/anyquiz-english .agents/skills/
```

</details>

<br/>

Development and measurement were done in Claude Code on Windows. Installing as a plugin from this repository was checked on Claude Code 2.1.336. In the Claude app, one paper has been generated end to end from an uploaded zip (PDF in, Word out). It has not been installed in Codex yet.

## How to use

Attach a paper or a passage and ask the way you normally would.

```
Make a new paper in the same format as this one (exam.pdf). Keep the same number of items.
```

```
Write 5 reading questions on this passage. Options ①–⑤.
```

```
Make a vocabulary list of 20 B1-level words on the environment. Meanings in Korean.
```

The skill first shows a table with its analysis of your paper and waits for your confirmation. One paper takes a few minutes.

### What you can and cannot give it

| | |
| :- | :- |
| ✅ Works | PDFs that contain text, pasted text, `.txt`, `.md`. Two-column PDFs are read too. Papers without an answer key are fine. |
| ❌ Does not work | **Scanned image PDFs, listening tests, subjects other than English.** The skill says so and stops. |

- Underlines and boxes are lost when text is read from a PDF. If a question says "the underlined part", the skill infers the target from context, so check it once in the analysis table.
- **Papers that mix in other question types**, such as grammar or written-response items, are accepted. Those items are still generated, but without the writing rules and checks, so they are listed at the top of the output as out of scope. Read those items yourself before using the paper.

## How it works

It does not write the paper in one pass. Analysis, generation, and verification are separate steps, and items that fail verification are regenerated up to twice.

```mermaid
flowchart LR
    A["Paper or passage<br/>(PDF, text)"] --> B["<b>1. Analyze</b><br/>record the format"]
    B --> C["<b>2. Generate</b><br/>new passages and items"]
    C --> D{"<b>3. Verify</b>"}
    D -- "pass" --> E["<b>4. Output</b><br/>Markdown · Word"]
    D -. "regenerate if a check fails" .-> C
```

1. **Analyze**: the format of the original (types, number of items, level, scoring, language of instructions, option style) is recorded in a fixed schema. Nothing that is not in the original is added.
2. **Generate**: new passages and items are written to that schema. The subject matter follows the original; the sentences are not reused. A script measures each original passage (sentence length and how much it varies, share of elementary-level words, how often words repeat), and the new passage is written to those values. Word level is read from the basic vocabulary list of the Korean national English curriculum (Ministry of Education Notice No. 2022-33), which ships with the skill. After the items are written, the wrong answer choices of main-idea, title, blank, implied-meaning, and inference items are rewritten in a separate pass that sees only the passage, the question, and the key.
3. **Verify**: three checks.
   - A script compares the format with the original. It also warns when a new passage has drifted from its original: easier or harder words, more even sentences, or less repetition.
   - A script measures overlap with the original sentences (six consecutive words, under 15%).
   - A separate solver, who cannot see the key, solves the paper again. If its answer differs from the key, or two answers are possible, that item is regenerated.
4. **Output**: items that still have an objection after two fixes are not dropped. They are listed at the top as needing review.

## How reliable is it

These numbers come from four papers that were never used while building the skill, run five times each, twenty runs in total (0.3.1). The method and full results are in [docs/measurement.md](docs/measurement.md) (Korean).

| Measured | Result |
| :- | :- |
| Papers that passed all five runs | **4 of 4** |
| Answer keys confirmed by an independent re-solve | **255 of 255 items** |
| Overlap with the original sentences | **0.8% at most** |
| Tokens per paper | about 160,000 |

In the final check before release (0.3.2), six papers, one passage, and one vocabulary list with no input were each run once. All eight runs passed the checks, and the solver's answers matched the key on all 68 items. Each was run only once.

The checks themselves were tested. On papers with 12 defects planted on purpose, the solver caught 11, and it raised no objection on the 26 items without defects.

**How closely a new passage follows its original (0.4.4).** Each new passage was paired with the original passage in the same slot, 33 pairs from three papers of 11 items. 0.4.4 was run twice per paper, once with a helper agent writing the wrong answer choices and once without; the table gives both values.

| Measured (average of 33 passages) | Original | 0.3.2 | 0.4.2 | 0.4.4 |
| :- | -: | -: | -: | -: |
| Sentence length, words | 19.7 | 19.7 | 19.2 | 19.2 to 19.6 |
| Spread of sentence length (standard deviation) | 8.6 | 6.0 | 8.5 | 8.2 to 8.5 |
| Share of beginner-level (CEFR A1) words | 67.1% | 75.0% | 71.4% | 67.7% to 68.2% |

In 0.3.2 the new passages had easier words and more even sentences than their originals. 0.4.2 closed most of that gap by matching word length, but its words were still easier. 0.4.4 matches the share of elementary-level words in the curriculum list instead, and the gap in word level is now within about one percentage point. The A1 figures come from a different, CEFR-graded word list that the skill does not use, so they serve as an outside check. The answer keys were re-solved independently and matched on all 33 items in both runs.

**Answer choices (0.4.4).** In earlier versions the five choices of an item came out at nearly the same length. Variation in choice length (standard deviation divided by the mean, in words) was 0.080 in the original items and 0.036 before the separate pass. With the separate pass it was 0.053 to 0.081. Whether the new wrong choices attract students as much as real ones do was not confirmed: a model's prediction of how students would answer did not move in either direction.

**What these numbers do not guarantee:**

- No person has graded the output carefully. The author read four generated papers and found no problem; that is all.
- Subtle defects were not tested, such as a wrong option that is only slightly worse than the answer, or English that is awkward but not wrong.
- An item whose answer has no clear basis in the passage, yet can be reached by elimination, may slip through.
- Those four papers had no out-of-scope items. The quality of grammar and written-response items has not been measured.
- The `passage` and `vocab` modes have only been run a few times. Nobody re-checks the meanings and parts of speech in a vocabulary list.
- The twenty-run measurement above was made on 0.3.1 and has not been repeated on 0.4.4. On 0.4.4 only the same-format mode was run, twice per paper.
- How attractive the wrong answer choices are has only been estimated by a model predicting student answers. No students have taken a generated paper.
- No one has tested whether a human reader can tell a new passage from an original. A model of the same family could, when shown the two side by side.

> [!IMPORTANT]
> **The output is a draft.** Read the answers and the English once before you give it to students.

## Known limits

- If you generate from the same paper several times, the storylines of the passages can come out similar: different sentences, same story. A one-sentence item can come out nearly identical.
- How closely a new passage resembles the original is not checked. Instead, the skill shows a one-line summary of the original and the new passage side by side, so you can judge the resemblance yourself.
- New passages use slightly easier words than the original (see the table above).
- Named people, figures, and sources appear less often than in passages taken from books, because the skill is told not to invent them.
- English only.
- Fine details such as table headers, the wording of the score table, and grading-criteria paragraphs come out slightly different from the original.
- A vocabulary table that has its own numbering, separate from the item numbers, gets a single item number. Its row in the score table also prints differently from the original.
- Elements with no place in the schema, such as a note in the paper header, a grading-criteria line, or a title attached to a passage, are dropped or placed elsewhere.
- A vocabulary list made without input does not print the topic and level you asked for, and there is no reference list to check whether the words fit that level.
- New passages are written by the model. It is told not to use real people or real figures, but facts are not guaranteed.

## Terms of use

This skill is a tool for making practice and test variations from **material you own or are permitted to use**. Do not use it to copy or redistribute other people's work.

- The papers and passages you upload are processed only within your own session. The skill does not store files or send them anywhere.
- You are responsible for reviewing the output and for how you use it.

## Repository layout

| Path | Contents |
| :- | :- |
| [`.claude-plugin/`](.claude-plugin/) | Plugin manifest and marketplace file, so Claude Code can install the repository as a plugin |
| [`skills/anyquiz-english/`](skills/anyquiz-english/) | The skill: `SKILL.md`, writing rules (`references/`), scripts (`scripts/`), the DOCX template and the curriculum word list (`assets/`) |
| [`docs/measurement.md`](docs/measurement.md) | Measurement method and results (Korean) |

The skill calls the scripts itself. To try one directly, run it with `--help`.

## License

[MIT](LICENSE)

---

# 한국어

<p align="center">
  <a href="#english">English</a> · <b>한국어</b>
</p>

<p align="center">
  <a href="#할-수-있는-것">할 수 있는 것</a> ·
  <a href="#설치">설치</a> ·
  <a href="#쓰는-법">쓰는 법</a> ·
  <a href="#어떻게-만드는가">만드는 방식</a> ·
  <a href="#얼마나-믿을-수-있는가">신뢰도</a> ·
  <a href="#알려진-한계">한계</a>
</p>

영어 문제지를 넣으면 **같은 형식의 새 문제지**를, 영어 지문을 넣으면 **그 지문으로 만든 문제**를 냅니다. [Agent Skills](https://agentskills.io) 표준을 읽는 도구(Claude, Claude Code, Codex 등)에서 씁니다.

> [!NOTE]
> 상태: 0.4.4입니다. 0.4.2에서 달라진 것: 낱말의 수준을 글자 수가 아니라 스킬에 실린 교육과정 어휘 목록으로 재고, 오답을 따로 다시 씁니다. 지금까지 잰 것과 재지 못한 것은 [얼마나 믿을 수 있는가](#얼마나-믿을-수-있는가)에 적었습니다.

## 할 수 있는 것

| 모드 | 넣는 것 | 나오는 것 |
| :- | :- | :- |
| **`format`** | 영어 문제지 (텍스트 PDF, 텍스트) | 유형·문항 수·수준·배점·보기 표기가 같은 새 문제지와 정답·해설 |
| **`passage`** | 영어 지문 | 그 지문을 그대로 실은 문제 (기본: 요지, 내용 일치, 추론, 제목, 빈칸) |
| **`vocab`** | 영어 글, 또는 수준과 주제 | 단어집 (단어·품사·뜻, 요청하면 예문) |

지원하는 문항 유형은 세 갈래입니다.

| 갈래 | 유형 |
| :- | :- |
| 빈칸 | 낱말 빈칸, (A)(B)(C) 낱말 고르기, 보기 상자에서 골라 쓰기 |
| 단어 | 단어집, 뜻 쓰기, 유의어 짝짓기, 뜻풀이 짝짓기 |
| 독해 | 요지·주제, 제목, 빈칸 추론, 내용 일치, 지칭 추론, 함축 의미, 추론, 글의 순서, 문장 삽입, 무관한 문장, 요약문 |

결과는 문제지와 정답·해설이 나뉜 마크다운이고, 요청하면 Word(DOCX)로도 내보냅니다.

## 설치

### Claude (웹·데스크톱 앱)

Python을 설치할 필요가 없습니다. 스크립트는 Claude 쪽 실행 공간에서 돕니다.

1. [릴리스](https://github.com/dhkim0066/ANYQUIZ/releases)에서 `ANYQUIZ-x.y.z.zip`을 받습니다. 압축은 풀지 않습니다. 저장소 첫 화면의 **Code → Download ZIP**은 저장소 전체라서 스킬로 올라가지 않습니다.
2. **설정 > 기능**에서 "코드 실행 및 파일 생성"이 켜져 있는지 확인합니다.
3. **플러그인** 화면에서 오른쪽 위의 **추가** → **플러그인 업로드**를 누르고 zip을 넣습니다.
4. 목록에 `anyquiz-english`가 "추가됨"으로 보이면 끝입니다. 새 대화에서 문제지를 붙이고 말하면 됩니다.

> [!TIP]
> 3번은 한국어 화면에서 2026년 11월에 확인한 순서입니다. 화면이 다르면 **사용자 정의 > 스킬**에서 `+` → "스킬 만들기" → "스킬 업로드"를 찾으세요.

<details>
<summary><b>Claude Code에서 쓰기</b></summary>

<br/>

**플러그인으로 설치 (권장).** Claude Code 세션에서 이렇게 칩니다.

```
/plugin install anyquiz --marketplace dhkim0066/ANYQUIZ
```

셸에서 하려면 이렇게 합니다.

```bash
claude plugin marketplace add dhkim0066/ANYQUIZ
claude plugin install anyquiz@anyquiz
```

그다음 스크립트가 쓰는 라이브러리를 설치합니다. Claude Code는 스크립트를 내 컴퓨터의 Python으로 돌립니다.

```bash
pip install -U "pdfplumber>=0.11.9" "pypdf>=6.21.4" jsonschema python-docx
```

세션에서 `/anyquiz:anyquiz-english`를 치거나 "이 문제지와 같은 형식으로 새 문제지 만들어 줘"처럼 말하면 됩니다. 나중에 새 버전을 받으려면 `claude plugin update anyquiz@anyquiz`를 실행합니다.

**프로젝트 스킬로 쓰기.** 한 프로젝트 안에만 두고 싶으면 저장소를 받아 그 프로젝트에서 스킬 폴더를 연결합니다.

```bash
git clone https://github.com/dhkim0066/ANYQUIZ.git
pip install -U "pdfplumber>=0.11.9" "pypdf>=6.21.4" jsonschema python-docx
```

```bash
mkdir -p .claude/skills
ln -s /경로/ANYQUIZ/skills/anyquiz-english .claude/skills/anyquiz-english
```

Windows에서는 `ln -s`가 복사본을 만듭니다. 명령 프롬프트에서 이렇게 합니다.

```
mkdir .claude\skills
mklink /J .claude\skills\anyquiz-english C:\경로\ANYQUIZ\skills\anyquiz-english
```

이 방법에서는 명령이 `/anyquiz-english`입니다.

> [!WARNING]
> **버전을 적은 까닭이 있습니다.** PDF를 읽는 라이브러리(pdfplumber가 쓰는 pdfminer.six)의 옛 버전에는 조작된 PDF를 열면 임의 코드가 실행되는 결함(CVE-2025-64512)이 있습니다. 예전에 설치해 둔 것이 있으면 위 명령으로 올려 주세요. 남에게 받은 PDF를 넣을 때 특히 그렇습니다.

</details>

<details>
<summary><b>Codex에서 쓰기</b></summary>

<br/>

저장소의 `.agents/skills/` 아래에 스킬 폴더를 둡니다. 의존성 설치는 Claude Code와 같습니다.

```bash
mkdir -p .agents/skills
cp -r /경로/ANYQUIZ/skills/anyquiz-english .agents/skills/
```

</details>

<br/>

개발과 측정은 Claude Code(Windows)에서 했습니다. 이 저장소를 플러그인으로 설치하는 것은 Claude Code 2.1.336에서 확인했습니다. Claude 앱에서는 zip을 올려 문제지 한 장을 끝까지 만들어 본 것이 한 번입니다(PDF 입력, Word 출력). Codex에서는 아직 설치해 보지 않았습니다.

## 쓰는 법

문제지나 지문을 붙이고 평소 말하듯 요청하면 됩니다.

```
이 문제지(exam.pdf)와 같은 형식으로 새 문제지를 만들어 줘. 문항 수는 원본과 같게.
```

```
이 지문으로 독해 문제 5개 만들어 줘. 발문은 한국어, 보기는 ①~⑤.
```

```
B1 수준 환경 주제 단어 20개로 단어집 만들어 줘. 뜻은 한국어.
```

스킬은 먼저 원본을 분석한 표를 보여 주고 확인을 받은 뒤 만듭니다. 문제지 한 장에 몇 분이 걸립니다.

### 넣을 수 있는 것과 없는 것

| 구분 | 내용 |
| :- | :- |
| ✅ 됩니다 | 텍스트가 들어 있는 PDF, 붙여넣은 글, `.txt`, `.md`. 2단 편집 PDF도 읽습니다. 정답지가 없는 문제지도 됩니다. |
| ❌ 안 됩니다 | **스캔한 이미지 PDF, 듣기 문제, 영어가 아닌 과목.** 그렇다고 알리고 멈춥니다. |

- PDF에서는 밑줄과 네모 상자가 사라집니다. 발문에 "밑줄 친"이 있으면 스킬이 문맥으로 대상을 짐작하므로, 분석 표에서 한 번 확인해 주세요.
- **어법, 서술형처럼 위 표에 없는 유형이 섞인 문제지**도 받습니다. 그 문항도 만들지만, 작성 규칙과 검사 없이 만든 것이라 출력 맨 위에 "지원 범위 밖 문항"으로 번호를 적어 둡니다. 쓰기 전에 그 문항은 꼭 직접 보세요.

## 어떻게 만드는가

한 번에 만들지 않습니다. 분석, 생성, 검증을 따로 거친 뒤 내보냅니다. 검증에서 걸린 문항은 두 번까지 다시 만듭니다.

```mermaid
flowchart LR
    A["문제지 · 지문<br/>(PDF, 텍스트)"] --> B["<b>1. 분석</b><br/>형식을 틀에 적기"]
    B --> C["<b>2. 생성</b><br/>새 지문과 문항 쓰기"]
    C --> D{"<b>3. 검증</b>"}
    D -- "통과" --> E["<b>4. 출력</b><br/>마크다운 · Word"]
    D -. "문제가 있으면 다시" .-> C
```

1. **분석**: 원본의 형식(유형, 문항 수, 수준, 배점, 발문 언어, 보기 표기)을 정해진 틀로 적습니다. 원본에 없는 것은 지어 넣지 않습니다.
2. **생성**: 그 틀에 맞춰 지문과 문항을 새로 씁니다. 소재는 원본을 따르고 문장은 다시 쓰지 않습니다. 원본 지문마다 문장 길이와 그 폭, 초등 수준 낱말의 비율, 낱말을 되풀이하는 정도를 스크립트가 재고, 새 지문은 그 값에 맞춰 씁니다. 낱말의 수준은 스킬에 함께 실린 영어과 교육과정 기본 어휘 목록(교육부 고시 제2022-33호)으로 잽니다. 문항을 다 쓴 뒤에는 요지·제목·빈칸·함축 의미·추론 문항의 오답만 지문, 발문, 정답을 보고 따로 다시 씁니다.
3. **검증**: 세 가지를 합니다.
   - 형식이 원본과 같은지 스크립트가 비교합니다. 새 지문이 원본에서 벗어났을 때도 알립니다(낱말이 쉬워지거나 어려워짐, 문장이 고르게 됨, 같은 말을 돌려 씀).
   - 원본 문장과 겹치는 정도를 스크립트가 잽니다(여섯 낱말 연속, 15% 미만).
   - 정답을 가린 문제지를 다른 풀이자가 다시 풉니다. 답이 다르거나 둘이 될 수 있으면 그 문항을 다시 만듭니다.
4. **출력**: 두 번 고쳐도 지적이 남은 문항은 빼지 않고 맨 위에 "검토 필요 문항"으로 표시합니다.

## 얼마나 믿을 수 있는가

스킬을 만들 때 쓰지 않은 문제지 네 장을 다섯 번씩, 모두 스무 번 돌려 잰 값입니다(0.3.1). 재는 방법과 전체 결과는 [측정 방법과 결과](docs/measurement.md)에 있습니다.

| 잰 것 | 결과 |
| :- | :- |
| 다섯 번 모두 끝까지 통과한 문제지 | **4장 중 4장** |
| 정답표가 맞는가 (풀이자 둘이 다시 풂) | **255문항 중 255문항** |
| 원본 문장과 겹침 | **최대 0.8%** |
| 한 번 만드는 데 드는 토큰 | 약 16만 |

공개 전 마지막 점검(0.3.2)에서는 문제지 여섯 장과 지문 하나, 입력 없는 단어집 하나를 한 번씩 돌렸습니다. 여덟 번 모두 검사를 통과했고, 풀이자의 답은 정답표와 모두 같았습니다(68문항). 한 번씩만 돌린 결과입니다.

검사 자체도 시험했습니다. 결함 12개를 일부러 넣은 문제지에서 풀이자는 11개를 잡았고, 결함이 없는 26문항에는 지적을 내지 않았습니다.

**새 지문이 원본을 얼마나 따라가는가 (0.4.4).** 같은 자리의 원본 지문과 새 지문을 하나씩 짝지어 쟀습니다. 11문항짜리 문제지 세 장의 33쌍입니다. 0.4.4는 문제지마다 두 번 돌렸습니다. 오답을 도우미 에이전트가 쓰게 한 번, 그러지 않고 한 번입니다. 표에는 두 값을 함께 적었습니다.

| 잰 것 (지문 33개의 평균) | 원본 | 0.3.2 | 0.4.2 | 0.4.4 |
| :- | -: | -: | -: | -: |
| 문장 길이 (낱말 수) | 19.7 | 19.7 | 19.2 | 19.2 ~ 19.6 |
| 문장 길이의 폭 (표준편차) | 8.6 | 6.0 | 8.5 | 8.2 ~ 8.5 |
| 입문 수준(CEFR A1) 낱말의 비율 | 67.1% | 75.0% | 71.4% | 67.7% ~ 68.2% |

0.3.2의 새 지문은 원본보다 낱말이 쉽고 문장 길이가 고르게 나왔습니다. 0.4.2는 낱말의 길이를 맞춰 그 차이를 대부분 줄였지만 낱말은 여전히 쉬웠습니다. 0.4.4는 길이 대신 교육과정 목록의 초등 수준 낱말 비율을 맞추고, 낱말 수준의 차이는 1%p 안팎으로 줄었습니다. A1 값은 스킬이 쓰지 않는 다른 목록(CEFR 등급 목록)으로 잰 것이라 바깥에서 본 확인값입니다. 정답은 따로 다시 풀어 두 번 모두 33문항이 정답표와 같았습니다.

**보기 (0.4.4).** 전에는 한 문항의 보기 다섯 개가 거의 같은 길이로 나왔습니다. 보기 길이의 들쭉날쭉함(낱말 수의 표준편차 ÷ 평균)이 원본 문항은 0.080인데 오답을 따로 쓰기 전에는 0.036이었습니다. 따로 쓴 뒤에는 0.053 ~ 0.081입니다. 새 오답이 실제 문항의 오답만큼 학생을 끄는지는 확인하지 못했습니다. 학생들이 어떻게 고를지를 모델에게 예측시킨 값은 어느 쪽으로도 움직이지 않았습니다.

**이 숫자가 보장하지 않는 것:**

- 사람이 꼼꼼히 채점한 적이 없습니다. 만든 사람이 네 장을 읽고 문제를 찾지 못한 것이 전부입니다.
- 미묘한 결함은 시험하지 못했습니다. 정답과 차이가 작은 오답, 어색하지만 틀리지는 않은 영어가 그렇습니다.
- 정답의 근거가 지문에 뚜렷하지 않은데 소거로 답이 나오는 문항은 검사가 놓칠 수 있습니다.
- 위 네 장에는 지원 범위 밖 문항이 없었습니다. 어법·서술형 문항의 품질은 잰 적이 없습니다.
- `passage` 모드와 `vocab` 모드는 몇 번 돌려 본 것이 전부입니다. 단어집의 뜻과 품사는 아무도 다시 확인하지 않습니다.
- 위의 스무 번 측정은 0.3.1에서 한 것이고 0.4.4로 다시 하지 않았습니다. 0.4.4는 문제지 형식 따라 만들기만, 문제지마다 두 번씩 돌렸습니다.
- 오답이 얼마나 끌리는지는 학생의 선택을 모델에게 예측시켜 본 것이 전부입니다. 만든 문제지를 학생이 풀어 본 적은 없습니다.
- 사람이 읽어서 새 지문과 원본을 가려낼 수 있는지는 시험하지 못했습니다. 같은 계열의 모델은 둘을 나란히 놓으면 가려냈습니다.

> [!IMPORTANT]
> **생성물은 초안입니다.** 학생에게 주기 전에 정답과 영어를 한 번 읽어 주세요.

## 알려진 한계

- 같은 문제지로 여러 번 만들면 지문의 줄거리가 비슷하게 나올 수 있습니다. 문장은 달라도 이야기가 같은 경우입니다. 한 문장짜리 문항은 거의 같은 문장이 다시 나오기도 합니다.
- 새 지문이 원본과 얼마나 닮았는지는 검사하지 않습니다. 대신 지문마다 원본과 새 글의 줄거리를 한 줄씩 나란히 적어 보여 주니, 닮은 정도는 직접 판단해 주세요.
- 새 지문의 낱말은 원본보다 조금 쉽게 나옵니다(위 표).
- 책에서 가져온 지문에 견주면 사람 이름, 수치, 출처가 덜 나옵니다. 지어내지 않게 했기 때문입니다.
- 영어만 됩니다.
- 표 머리글, 배점표 문구, 채점 기준 문단 같은 세부 모양은 원본과 조금 다르게 나옵니다.
- 원본의 문항 번호와 따로 번호가 매겨진 어휘 표는 문항 번호 하나가 붙어 나옵니다. 배점표의 그 줄도 원본과 다르게 찍힙니다.
- 문제지 머리의 주석, 채점 기준 줄, 지문에 딸린 제목처럼 담을 자리가 없는 요소는 빠지거나 다른 자리에 실립니다.
- 입력 없이 만든 단어집에는 요청한 주제와 수준이 찍히지 않습니다. 낱말이 그 수준에 맞는지 대조할 기준 목록도 없습니다.
- 새 지문은 모델이 쓴 글입니다. 실존 인물과 실제 수치를 쓰지 않게 했지만 사실 관계는 보장하지 않습니다.

## 이용 안내

이 스킬은 **본인에게 권리가 있거나 이용이 허락된 자료**로 학습·출제용 변형 문제를 만드는 도구입니다. 타인의 저작물을 복제하거나 재배포하는 용도로 쓰지 마십시오.

- 올린 문제지와 지문은 사용자의 세션 안에서만 처리됩니다. 이 스킬은 파일을 따로 저장하거나 밖으로 보내지 않습니다.
- 생성물의 검토와 이용에 따른 책임은 사용자에게 있습니다.

## 저장소 구성

| 경로 | 내용 |
| :- | :- |
| [`.claude-plugin/`](.claude-plugin/) | 플러그인 설명 파일과 마켓플레이스 파일. Claude Code가 이 저장소를 플러그인으로 설치할 때 읽습니다 |
| [`skills/anyquiz-english/`](skills/anyquiz-english/) | 스킬 본체. `SKILL.md`, 작성 규칙(`references/`), 스크립트(`scripts/`), DOCX 템플릿과 교육과정 어휘 목록(`assets/`) |
| [`docs/measurement.md`](docs/measurement.md) | 측정 방법과 결과 |

스크립트는 스킬이 알아서 부릅니다. 직접 써 보려면 각 스크립트에 `--help`를 붙여 실행하세요.

## 라이선스

[MIT](LICENSE)
