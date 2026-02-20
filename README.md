# 📚 transcript-to-book

**Turn voice transcripts into a book manuscript using Claude AI**

[![GitHub Sponsors](https://img.shields.io/github/sponsors/KANGBOLA?style=flat-square&logo=github&color=EA4AAA)](https://github.com/sponsors/KANGBOLA)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python)](https://python.org)
[![Claude AI](https://img.shields.io/badge/Powered%20by-Claude%20AI-orange?style=flat-square)](https://anthropic.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

> "Zero to One" started as Stanford lecture notes.
> Your recordings can become the next business bestseller.

---

## ✨ What It Does

```
Voice recordings / Lecture notes / Transcripts
                    ↓
        Claude AI analyzes themes
                    ↓
        Generates book outline
                    ↓
        Writes each chapter
                    ↓
        Complete book manuscript (Markdown)
```

---

## 🚀 Quick Start

```bash
pip install transcript-to-book

# Set your API key
export ANTHROPIC_API_KEY=sk-ant-...

# Convert transcripts to book
t2b --input ./my-transcripts --output ./my-book

# Choose writing style
t2b --input ./notes --style zero-to-one --language ko
t2b --input ./notes --style narrative --language en
```

---

## 📖 Writing Styles

| Style | Description | Like... |
|-------|-------------|---------|
| `zero-to-one` | Contrarian, provocative, strong thesis | Zero to One, The Hard Thing |
| `narrative` | Story-driven, accessible | Lean Startup, Start with Why |
| `academic` | Structured, evidence-based | Business school textbook |

---

## 📥 Supported Input Formats

- `.txt` — Plain text transcripts (ClovaNote, Otter.ai, etc.)
- `.md` — Markdown notes
- `.json` — Structured transcript exports

---

## 📄 Example Output

**Input**: 20 ClovaNote recordings about startup experiences

**Output**:
```markdown
# 창업의 진실
## 강의실에서 발견한 제로투원의 비밀

---

## 들어가며

진짜 창업은 아무도 가르쳐주지 않는다...

---

# Chapter 1: 왜 복사하면 안 되는가

**모든 창업가는 처음에 같은 실수를 한다.**
기존에 성공한 것을 더 잘 만들면 된다고 생각하는 것이다...
```

---

## 💰 Cost Estimate

- 20 transcripts → Full book manuscript
- ≈ $2-5 in Claude API costs (Sonnet model)
- One-time cost per book

---

## 🗺️ Roadmap

- [ ] Export to DOCX / PDF
- [ ] Chapter-by-chapter refinement mode
- [ ] Co-author mode (multiple speakers)
- [ ] Publisher submission formatting
- [ ] Web interface

---

## 💖 Support

If this tool helps you write your book:

[![Sponsor on GitHub](https://img.shields.io/badge/Sponsor-%E2%9D%A4-EA4AAA?style=for-the-badge&logo=github)](https://github.com/sponsors/KANGBOLA)

---

## 📄 License

MIT
