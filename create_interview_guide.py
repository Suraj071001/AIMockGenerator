from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

OUT = "AI_Mock_Generator_Interview_Guide.docx"
BLUE = RGBColor(46, 116, 181)
DARK = RGBColor(31, 77, 120)
GRAY = RGBColor(85, 85, 85)

doc = Document()
sec = doc.sections[0]
sec.top_margin = sec.bottom_margin = Inches(0.75)
sec.left_margin = sec.right_margin = Inches(0.8)
sec.header_distance = sec.footer_distance = Inches(0.35)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(5)
normal.paragraph_format.line_spacing = 1.08
for name, size, color, before, after in [("Heading 1", 15, BLUE, 13, 6), ("Heading 2", 12, DARK, 9, 4)]:
    st = styles[name]
    st.font.name = "Calibri"; st.font.size = Pt(size); st.font.color.rgb = color
    st.font.bold = True
    st.paragraph_format.space_before = Pt(before); st.paragraph_format.space_after = Pt(after)

def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), fill); tcPr.append(shd)

def set_cell_text(cell, text, bold=False, color=None, size=9):
    cell.text = ""
    p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text); r.bold = bold; r.font.size = Pt(size)
    if color: r.font.color.rgb = color
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers)); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"
    for i, h in enumerate(headers):
        set_cell_text(t.rows[0].cells[i], h, True, RGBColor(255,255,255), 9); shade(t.rows[0].cells[i], "2E74B5")
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row): set_cell_text(cells[i], val, False, None, 8.6)
    if widths:
        for row in t.rows:
            for cell, w in zip(row.cells, widths): cell.width = Inches(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return t

def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(2)
    p.add_run(text)

def numbered(text):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.space_after = Pt(2)
    p.add_run(text)

def qa(q, a):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(5); p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Q: " + q); r.bold = True; r.font.color.rgb = DARK
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
    p.add_run("Answer: ").bold = True; p.add_run(a)

# Header and footer
header = sec.header.paragraphs[0]
header.text = "AI MOCK GENERATOR | INTERVIEW PREP"
header.runs[0].font.size = Pt(8); header.runs[0].font.color.rgb = GRAY
footer = sec.footer.paragraphs[0]; footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
footer.add_run("PersonalMock project study guide") .font.size = Pt(8)

# Cover
p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(55); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("INTERVIEW PREP GUIDE"); r.bold = True; r.font.size = Pt(12); r.font.color.rgb = BLUE
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(10)
r = p.add_run("AI Mock Generator"); r.bold = True; r.font.size = Pt(30); r.font.color.rgb = DARK
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(22)
r = p.add_run("Concise project explanation, working flow, technology stack, and interview-ready answers"); r.italic = True; r.font.size = Pt(13); r.font.color.rgb = GRAY
table(["What it does", "Core value"], [["Generates topic-based multiple-choice mock questions with AI.", "Turns an open-ended study topic into an interactive, auto-scored practice quiz."]], [3.1, 3.1])
doc.add_paragraph()
doc.add_heading("30-second introduction", 1)
p = doc.add_paragraph()
p.add_run("Say this: ").bold = True
p.add_run("“AI Mock Generator is a full-stack web application that creates MCQ practice tests from a user-provided topic. The Next.js frontend collects the topic and desired number of questions, then calls an Express backend. The backend validates the request with Zod, selects an available LLM through LangChain, and enforces a structured response schema. The frontend stores the generated quiz in session storage, lets users answer it, and calculates the score locally.”")
doc.add_heading("One-minute walkthrough", 1)
for x in [
    "A user enters a topic or prompt, such as ‘advanced React + TypeScript interview questions’, and selects a question count.",
    "The frontend sends POST /questions with { query, nQuestions } to the backend URL defined by NEXT_PUBLIC_BACKEND_URL (or localhost:5501).",
    "Express parses JSON; Zod rejects malformed input and restricts the backend count to 1–25.",
    "The LangChain model factory loads environment variables and chooses OpenAI, Gemini, or Groq based on PROVIDER and available API keys.",
    "LangChain withStructuredOutput instructs the model to return the exact quiz shape: questions, four options, and a 1-based correct option.",
    "The frontend saves the returned object in sessionStorage and navigates to /mock. The mock page restores it, records selected answers, and computes the final score in React state.",
]: numbered(x)

doc.add_page_break()
doc.add_heading("Architecture and working flow", 0)
doc.add_paragraph("This is a client-server application. The UI is deliberately separated from the AI/provider logic so model credentials remain on the server.")
table(["Layer", "Responsibility", "Key implementation"], [
    ["Frontend", "Collect input, render the quiz, track choices, display score.", "Next.js App Router + React client components"],
    ["HTTP API", "Receive requests, validate data, return JSON or errors.", "Express 5, CORS, express.json()"],
    ["AI orchestration", "Select a provider and request schema-conforming quiz data.", "LangChain + withStructuredOutput"],
    ["Validation contract", "Prevent invalid input/output shapes from flowing through the app.", "Zod schemas, shared conceptual shape"],
    ["Ephemeral browser state", "Carry generated quiz between pages without a database.", "sessionStorage"],
], [1.1, 2.6, 2.5])
doc.add_heading("Request lifecycle", 1)
for x in [
    "Home page: controlled React state holds topic, count, and loading status.",
    "Submit: apiFetch issues a JSON POST request; the button is disabled while generating.",
    "Backend: MockQAInputSchema.parse validates query and nQuestions. Errors are returned as HTTP 400 JSON.",
    "Model: createChatModel reads dotenv once, applies temperature 0.2 for more consistent results, and selects a configured model.",
    "Response: the model returns MockQAOutput; Express serializes it to JSON.",
    "Quiz page: each radio selection is stored as a 1-based index, matching correctOption. On submit, the app compares answers and shows score / total.",
]: numbered(x)
doc.add_heading("Why this design?", 1)
bullet("Keeping the LLM call in the backend protects API keys and centralizes provider configuration.")
bullet("Structured output reduces fragile text parsing and makes the UI predictable.")
bullet("sessionStorage is a lightweight choice for a single-session quiz; no account or persistence is required.")
bullet("Client-side scoring is fast and avoids an unnecessary API call because answers are already in the response.")

doc.add_heading("Technology stack", 0)
table(["Technology", "Where used", "Why it fits"], [
    ["Next.js 16 / React 19", "Frontend", "Component-based UI, routing, client state, and modern app structure."],
    ["TypeScript", "Both frontend and backend", "Static types improve safety and editor support."],
    ["Tailwind CSS 4 + shadcn/Radix", "Frontend UI", "Fast, responsive styling and reusable accessible UI primitives."],
    ["Express 5", "Backend API", "Small, familiar HTTP server for a focused REST endpoint."],
    ["LangChain", "Backend AI layer", "Provider abstraction and structured-output support."],
    ["OpenAI / Gemini / Groq", "LLM providers", "Flexible choice of model vendors through environment configuration."],
    ["Zod", "Request and model response schemas", "Runtime validation and TypeScript type inference."],
    ["dotenv", "Backend configuration", "Loads API keys and PROVIDER from environment variables."],
    ["CORS", "Backend middleware", "Allows the separate frontend origin to call the API during development."],
], [1.6, 1.7, 2.9])

doc.add_page_break()
doc.add_heading("Code-level explanation you can discuss", 0)
doc.add_heading("Important files", 1)
table(["File", "Interview-ready explanation"], [
    ["backend/src/server.ts", "Defines health check and POST /questions. It parses JSON, enables CORS, validates input, invokes the generator, and returns a safe error response."],
    ["backend/src/schema/mockQA.ts", "The source of truth for input/output contracts: non-empty query, bounded count, questions with four options, and a 1–4 correct answer index."],
    ["backend/src/agent/lc-models.ts", "Provider factory. It loads environment values once and chooses OpenAI, Gemini, or Groq, with a low temperature for stable quizzes."],
    ["backend/src/agent/generateQuestions.ts", "Builds system/user prompts and uses LangChain structured output so downstream code receives JSON shaped like the Zod schema."],
    ["frontend/app/page.tsx", "Input form with loading state, client-side count clamping, API call, sessionStorage handoff, and navigation."],
    ["frontend/app/mock/page.tsx", "Restores quiz data, redirects if unavailable, captures answers, calculates score, resets attempts, and renders visual feedback."],
    ["frontend/app/service/api.ts", "A small typed fetch wrapper that applies JSON headers and converts non-2xx responses into JavaScript errors."],
], [2.45, 3.75])
doc.add_heading("Data contracts", 1)
doc.add_paragraph("Request: { query: string, nQuestions?: number }. Response: { questions: [{ question: string, options?: string[4], correctOption: 1|2|3|4 }] }. The UI treats option positions as 1-based so they match correctOption directly.")
doc.add_heading("Provider selection order", 1)
doc.add_paragraph("If PROVIDER is set to openai, gemini, or groq, that provider is chosen. Without an explicit provider, the code prefers any available key in this order: OpenAI, Gemini, then Groq. The intended API key environment variables are OPENAI_API_KEY, GEMINI_API_KEY, and GROQ_API_KEY.")
doc.add_heading("Security and reliability points", 1)
bullet("API keys belong only in the backend .env file; never expose them through NEXT_PUBLIC_ variables.")
bullet("Zod validates untrusted HTTP input and constrains the expected model output, but production should also handle provider timeouts, retries, and rate limits.")
bullet("CORS should be restricted to the deployed frontend domain rather than allowing all origins in production.")
bullet("The health endpoint is useful for simple deployment/readiness checks.")

doc.add_heading("Likely interview questions and strong answers", 0)
qa("What problem does this project solve?", "It creates a quick, personalized MCQ practice set from any topic. The user does not need a prebuilt question bank; the AI generates the assessment on demand.")
qa("Explain the full request flow.", "The browser submits topic and count to POST /questions. Express validates it with Zod, LangChain calls the selected LLM with a structured output schema, the backend returns JSON, and the frontend stores it in sessionStorage before rendering and scoring the quiz.")
qa("Why use a backend instead of calling the model directly from React?", "The backend protects provider API keys, keeps provider logic in one place, validates requests, and lets us add rate limiting, logging, caching, or authentication later without exposing secrets.")
qa("What does withStructuredOutput solve?", "LLMs naturally return text, which can be inconsistent. Structured output asks the model for a response matching the Zod schema, so the application receives predictable fields instead of manually parsing prose or markdown.")
qa("Why use Zod when TypeScript already has types?", "TypeScript types disappear at runtime. Zod validates real external data at runtime and also infers TypeScript types, so it protects the API boundary and keeps types aligned with validation.")

doc.add_page_break()
doc.add_heading("More interview questions and answer cues", 0)
qa("Why support multiple LLM providers?", "It avoids vendor lock-in and gives flexibility around cost, speed, availability, and model quality. The provider factory hides provider-specific setup behind one createChatModel interface.")
qa("Why is temperature set to 0.2?", "Quiz generation benefits from consistency and accurate formatting more than creative variation. A low temperature reduces randomness while still allowing topic-specific questions.")
qa("Why use sessionStorage? What are its limits?", "It is simple for transient single-tab quiz data and avoids building a database. It is cleared when the tab/session ends, is not shared across devices, and does not support user history. For persistence, I would use a database tied to authenticated users.")
qa("How is the score calculated?", "The app stores the selected option as index + 1. On submit, it loops over answerable questions and increments the score when selectedAnswers[index] equals correctOption. This is client-side because the response already includes the answer key.")
qa("How do you handle invalid requests?", "MockQAInputSchema.parse throws on invalid input. The route catch block returns status 400 with a generic error and a message. In production I would distinguish client validation from provider failures and use appropriate 4xx/5xx status codes.")
qa("What happens if the user refreshes the quiz page?", "The page reads data from sessionStorage, so it can survive a normal reload in the same session. If it is missing or corrupt, the app redirects to the home page.")
qa("How would you test this application?", "Unit-test Zod schemas, provider selection, score calculation, and apiFetch. Integration-test POST /questions with a mocked model. Use component/e2e tests for form validation, loading, redirect, answer selection, scoring, and API failures.")
qa("How would you deploy it?", "Deploy the Next.js frontend and Express backend separately or in a single compatible platform. Configure NEXT_PUBLIC_BACKEND_URL on the frontend; configure PROVIDER and the selected server-side API key on the backend; restrict CORS to the frontend URL.")
qa("What would you improve first?", "Add user-facing error messages and loading/error recovery, enforce a single question-count limit across UI and API, add provider-key availability validation, and harden production concerns such as rate limiting, logging, retries, and CORS allowlisting.")

doc.add_heading("Honest observations and improvements", 0)
table(["Observation", "Why it matters", "How I would improve it"], [
    ["Question count differs by layer", "UI label says 1–15, UI clamp allows 1–20, API permits 1–25. This can confuse users.", "Define one shared constant/schema or fetch limits from the backend; make label, input max, and validation agree."],
    ["Forced provider may have no matching API key", "The factory selects the named provider even if its key is absent, causing a later provider error.", "Validate the chosen provider’s key during startup/request and return a clear configuration error."],
    ["Fallback model is Groq", "If no key exists, it still constructs a Groq model and will fail when invoked.", "Fail fast with a clear ‘no provider configured’ error; document required environment variables."],
    ["Options are optional in output schema", "The UI can render an unanswerable question and excludes it from the score.", "Make options required for an MCQ-only product, or explicitly support a second question type."],
    ["Correct answers go to the browser", "Fine for practice mode, but users can inspect session data.", "For high-stakes assessments, keep answer keys and scoring on the server."],
    ["No visible UI error state", "The error is logged to console, so a user may not know what failed.", "Store an error message in React state and show an accessible retryable alert."],
], [1.5, 2.25, 2.45])

doc.add_heading("Rapid revision checklist", 0)
for x in [
    "Project: AI-generated MCQ practice quiz, full-stack Next.js + Express application.",
    "Flow: form -> POST /questions -> Zod validation -> LangChain structured LLM output -> sessionStorage -> quiz/scoring.",
    "Key design choices: backend for keys, Zod for runtime safety, structured output for reliable JSON, low temperature for stable questions.",
    "State: React useState for form/answers/score; sessionStorage for temporary navigation state.",
    "Be ready to name improvements: consistent limits, real error UI, provider validation, rate limiting, CORS restriction, tests, persistence/authentication.",
]: bullet(x)
doc.add_paragraph()
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Tip: explain the intent first, then name the file or technology that implements it."); r.bold = True; r.font.color.rgb = DARK

doc.save(OUT)
print(OUT)
