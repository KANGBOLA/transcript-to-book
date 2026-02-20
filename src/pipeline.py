"""
transcript-to-book: Turn voice transcripts into book manuscripts using Claude AI
Inspired by how "Zero to One" was born from Stanford lecture notes.
"""

import json
import argparse
from pathlib import Path
from datetime import datetime
import anthropic


class TranscriptToBook:
    """
    Pipeline: Raw transcripts → Structured book manuscript

    Inspired by Peter Thiel's Zero to One, which started as lecture notes.
    """

    BOOK_STYLES = {
        'zero-to-one': {
            'name': 'Zero to One Style',
            'description': 'Contrarian thinking, provocative questions, strong thesis per chapter',
            'prompt': """You write like Peter Thiel in Zero to One:
- Each chapter starts with a provocative, counterintuitive question
- Strong, opinionated thesis statements
- Challenges conventional wisdom directly
- Mix of philosophy, business insight, and concrete examples
- Short, punchy sentences. No fluff.
- First-person authority: "I believe...", "The lesson is..."
- Ends each chapter with a memorable insight"""
        },
        'narrative': {
            'name': 'Narrative Business Book',
            'description': 'Story-driven, like The Lean Startup or Start with Why',
            'prompt': """You write engaging business narratives:
- Opens with a compelling story or scenario
- Weaves personal anecdotes with universal lessons
- Uses the "what, so what, now what" structure
- Accessible to general readers, not just experts
- Conversational but authoritative tone"""
        },
        'academic': {
            'name': 'Academic/Textbook',
            'description': 'Structured, evidence-based, like a business school textbook',
            'prompt': """You write structured academic content:
- Clear learning objectives per chapter
- Theory → Example → Application structure
- Evidence and data-driven arguments
- Definitions and key terms highlighted
- Summary and discussion questions at chapter end"""
        }
    }

    def __init__(self, api_key: str, style: str = 'zero-to-one', language: str = 'ko'):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.style = self.BOOK_STYLES.get(style, self.BOOK_STYLES['zero-to-one'])
        self.language = language
        self.model = 'claude-sonnet-4-6'

    def analyze_transcripts(self, transcripts: list[str]) -> dict:
        """Step 1: Extract key themes and create book outline from all transcripts."""
        print("📊 Step 1: Analyzing transcripts and extracting themes...")

        combined = '\n\n---\n\n'.join(transcripts[:10])  # First 10 for analysis
        truncated = combined[:15000]

        lang_instruction = "Respond in Korean (한국어)." if self.language == 'ko' else "Respond in English."

        response = self.client.messages.create(
            model=self.model,
            max_tokens=3000,
            messages=[{
                'role': 'user',
                'content': f"""Analyze these transcripts from lectures/talks about entrepreneurship and business.
{lang_instruction}

Extract and organize:
1. The 5-7 most powerful, recurring themes or insights
2. The author's unique perspective/worldview
3. Key stories or examples mentioned
4. Contrarian or surprising viewpoints
5. Proposed book structure (chapters with working titles)

For each chapter propose:
- A provocative title (Zero to One style)
- The central thesis/argument
- Key supporting points from the transcripts
- A memorable opening question

Return as structured JSON.

Transcripts:
{truncated}"""
            }]
        )

        text = response.content[0].text
        # Try to extract JSON
        try:
            json_match = __import__('re').search(r'\{[\s\S]+\}', text)
            if json_match:
                return json.loads(json_match.group())
        except Exception:
            pass

        return {'raw_analysis': text}

    def write_chapter(self, chapter_info: dict, relevant_excerpts: str, chapter_num: int) -> str:
        """Step 2: Write a full chapter from outline + relevant transcript excerpts."""
        print(f"✍️  Writing Chapter {chapter_num}: {chapter_info.get('title', 'Untitled')}...")

        lang_instruction = "Write in Korean (한국어)." if self.language == 'ko' else "Write in English."

        response = self.client.messages.create(
            model=self.model,
            max_tokens=4000,
            messages=[{
                'role': 'user',
                'content': f"""{self.style['prompt']}

{lang_instruction}

Write Chapter {chapter_num} of a business book with these parameters:

Chapter Title: {chapter_info.get('title', '')}
Central Thesis: {chapter_info.get('thesis', '')}
Key Points: {json.dumps(chapter_info.get('key_points', []), ensure_ascii=False)}

Use these raw transcript excerpts as the source material (transform, don't copy):
{relevant_excerpts[:5000]}

Requirements:
- Length: 2000-3000 words
- Start with a bold, provocative opening question or statement
- Weave transcript insights into flowing prose (not Q&A format)
- Include 1-2 concrete examples or stories
- End with a memorable, quotable insight
- Use ## for subheadings within the chapter

Write the complete chapter now:"""
            }]
        )

        return response.content[0].text

    def write_introduction(self, analysis: dict) -> str:
        """Write the book introduction."""
        print("📖 Writing Introduction...")

        lang_instruction = "Write in Korean (한국어)." if self.language == 'ko' else "Write in English."

        response = self.client.messages.create(
            model=self.model,
            max_tokens=2000,
            messages=[{
                'role': 'user',
                'content': f"""{self.style['prompt']}

{lang_instruction}

Write a compelling book introduction (서론/들어가며) based on this analysis:
{json.dumps(analysis, ensure_ascii=False, indent=2)[:3000]}

The introduction should:
- Hook the reader immediately with a bold claim
- Explain why this book exists and who it's for
- Preview the journey ahead
- Be 800-1200 words
- Reference how this book came from real experience (lectures/talks)"""
            }]
        )

        return response.content[0].text

    def process(self, input_dir: Path, output_dir: Path) -> Path:
        """Full pipeline: transcripts → complete book manuscript."""
        output_dir.mkdir(exist_ok=True)

        # Load all transcript files
        print(f"📂 Loading transcripts from {input_dir}...")
        transcript_files = sorted(
            list(input_dir.glob('*.txt')) +
            list(input_dir.glob('*.md')) +
            list(input_dir.glob('*.json'))
        )

        if not transcript_files:
            raise ValueError(f"No transcript files found in {input_dir}")

        print(f"📝 Found {len(transcript_files)} transcript files")

        transcripts = []
        for f in transcript_files:
            content = f.read_text(encoding='utf-8')
            transcripts.append(f"=== {f.stem} ===\n{content}")

        # Step 1: Analyze all transcripts
        analysis = self.analyze_transcripts(transcripts)

        # Save analysis
        analysis_path = output_dir / 'book_analysis.json'
        analysis_path.write_text(json.dumps(analysis, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f"💾 Analysis saved to {analysis_path}")

        # Step 2: Write introduction
        intro = self.write_introduction(analysis)

        # Step 3: Write each chapter
        chapters = analysis.get('chapters', [])
        if not chapters and 'raw_analysis' in analysis:
            print("⚠️  Using simple chapter structure (JSON parsing failed)")
            chapters = [
                {'title': f'Chapter {i+1}', 'thesis': '', 'key_points': []}
                for i in range(5)
            ]

        chapter_texts = []
        for i, chapter in enumerate(chapters, 1):
            # Find relevant excerpts for this chapter
            relevant = '\n\n'.join(transcripts[:3])
            chapter_text = self.write_chapter(chapter, relevant, i)
            chapter_texts.append((chapter.get('title', f'Chapter {i}'), chapter_text))

        # Step 4: Assemble manuscript
        print("📚 Assembling final manuscript...")
        manuscript = self._assemble_manuscript(intro, chapter_texts, analysis)

        # Save manuscript
        timestamp = datetime.now().strftime('%Y%m%d')
        output_path = output_dir / f'manuscript_{timestamp}.md'
        output_path.write_text(manuscript, encoding='utf-8')

        print(f"\n🎉 Manuscript complete!")
        print(f"📄 Saved to: {output_path}")
        print(f"📊 Word count: ~{len(manuscript.split()):,} words")

        return output_path

    def _assemble_manuscript(self, intro: str, chapters: list[tuple], analysis: dict) -> str:
        """Assemble all parts into final manuscript."""
        title = analysis.get('title', '창업의 진실')
        subtitle = analysis.get('subtitle', '강의실에서 발견한 제로투원의 비밀')
        author = analysis.get('author', '')

        parts = [
            f"# {title}",
            f"## {subtitle}" if subtitle else '',
            f"*{author}*" if author else '',
            '',
            '---',
            '',
            '## 들어가며 (Introduction)',
            '',
            intro,
            '',
            '---',
            '',
        ]

        for i, (title_ch, content) in enumerate(chapters, 1):
            parts.extend([
                f'# Chapter {i}: {title_ch}',
                '',
                content,
                '',
                '---',
                '',
            ])

        parts.extend([
            '## 나가며 (Conclusion)',
            '',
            '*[To be written]*',
            '',
        ])

        return '\n'.join(parts)


def main():
    parser = argparse.ArgumentParser(
        description='📚 Transform voice transcripts into a book manuscript',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python pipeline.py --input ./transcripts --output ./manuscript
  python pipeline.py --input ./notes --style narrative --language en
  python pipeline.py --input ./clova-exports --style zero-to-one --language ko
        """
    )
    parser.add_argument('--input', required=True, help='Directory with transcript files')
    parser.add_argument('--output', default='./manuscript', help='Output directory')
    parser.add_argument('--api-key', help='Claude API key (or set ANTHROPIC_API_KEY env var)')
    parser.add_argument('--style', default='zero-to-one',
                        choices=['zero-to-one', 'narrative', 'academic'],
                        help='Writing style')
    parser.add_argument('--language', default='ko', choices=['ko', 'en'],
                        help='Output language')

    args = parser.parse_args()

    import os
    api_key = args.api_key or os.environ.get('ANTHROPIC_API_KEY')
    if not api_key:
        parser.error('API key required. Use --api-key or set ANTHROPIC_API_KEY env var')

    pipeline = TranscriptToBook(
        api_key=api_key,
        style=args.style,
        language=args.language
    )

    pipeline.process(Path(args.input), Path(args.output))


if __name__ == '__main__':
    main()
