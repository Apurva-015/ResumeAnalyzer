# Resume Parser and Candidate Ranking

A Python application that extracts structured information from resumes and ranks candidates against a job description.

The application reads PDF and DOCX resume files, uses the Groq API with Pydantic schemas, and compares each parsed resume with the job description.

## Features

- Reads resumes from PDF and DOCX files
- Extracts candidate name, contact details, experience, skills, education, projects, and certifications
- Compares candidates against required and preferred job skills
- Produces a match score from 0 to 100
- Displays the top two and lowest two candidates
- Uses structured JSON output with Pydantic validation

## Project Structure

```text
week1/day5/
├── main.py          # Basic project entry point
├── resume_parser.py # Resume parsing and candidate ranking script
├── resumes/         # PDF and DOCX resume files
├── pyproject.toml   # Project dependencies
├── uv.lock          # Locked dependency versions
└── README.md
```

## Requirements

- Python 3.11 or newer
- A Groq API key
- [uv](https://docs.astral.sh/uv/) or a compatible Python package manager

## Installation

From the `week1/day5` directory, install the dependencies:

```powershell
uv sync
```

Create a `.env` file in the project directory and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

## Usage

Place PDF or DOCX files inside the `resumes` directory, then run:

```powershell
uv run python resume_parser.py
```

The script processes every supported resume in the folder and prints:

1. Processing progress for each resume
2. An individual match score
3. The top two candidates
4. The lowest two candidates
5. Matching and missing skills plus the final verdict from the AI analysis

## Example Output

```text
Processing: candidate.pdf
Score: 82.0

TOP 2 CANDIDATES
Candidate Name - 82.0 %
{...candidate match details...}

LOWEST 2 CANDIDATES
Candidate Name - 45.0 %
{...candidate match details...}
```

## Configuration

The application currently uses:

- Groq model: `openai/gpt-oss-120b`
- Resume folder: `resumes`
- Supported file types: `.pdf` and `.docx`
- Built-in job description: Amazon SDE-I role

The job description and scoring prompt can be changed in `resume_parser.py`.

## Dependencies

- `groq` - Groq API client
- `pydantic` - Structured response schemas and validation
- `pypdf` - PDF text extraction
- `python-docx` - DOCX text extraction
- `python-dotenv` - Environment variable loading

## Notes

- The script requires a valid `GROQ_API_KEY`.
- Resume text quality may vary depending on the PDF or DOCX formatting.
- API calls can take several seconds and may be subject to Groq rate limits.