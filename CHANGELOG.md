# Changelog

What changed in each version of Sanad, newest first. The release page of each version shows only its own changes.

### 0.3.20

- **Fixed: "language model unavailable (JSONDecodeError …): quoted articles only".** Some models (local models in
  Ollama or LM Studio, Gemini, Groq, free models) answer with their reasoning first (`<think>…</think>`), wrap the
  answer in a code block, or ignore the JSON format. Sanad now reads these replies, asks once more in a simpler JSON
  mode when needed, and gives the model enough room to finish. When a reply really cannot be used, the message says
  why (empty reply, cut reply, plain text instead of JSON).

### 0.3.19

- **Fixed: Offline mode ignored the models on the computer.** With Cloudflare chosen for search by meaning, switching
  to Offline fell back to keyword search even when the local models were installed. Offline now uses them (nothing is
  sent), and **API keys → Search by meaning** says which search is in use.

### 0.3.18

- **The law pack, the rulings and the phone law pack now come from the dataset's new address,
  [ayyoubsg/sanad-lawpack-moroccan-law](https://huggingface.co/datasets/ayyoubsg/sanad-lawpack-moroccan-law).**
  Older versions keep working: Hugging Face forwards the old address to the new one.

### 0.3.17

- **A public version you can host for free** (`deploy/huggingface/`): Sanad as a Hugging Face Space that anyone can open.
  - **Nothing about visitors is stored on the server:** each question is answered in memory and forgotten (no history,
    no logs of the questions, the name masking is wiped after each answer); conversations stay only in the visitor's
    own browser.
  - **Safe to share:** visitors can only ask and read the law; settings, keys, updates, uploads and the toolkit are
    closed; questions are limited per visitor (20 per hour, 60 per day by default).
  - **An API for other websites** (`POST /v1/public/ask`), one key and one daily limit per website.
- The desktop app is unchanged.

### 0.3.16

- **Download the models from inside the app.** **API keys → Search by meaning** now has install buttons, with progress
  and a Stop button (a stopped download continues the next time):
  - **Install the small model (about 1 GB):** sorts the results by meaning; for every computer, also under 16 GB.
  - **Install the models on this computer (about 5 GB):** search by meaning without Cloudflare, also in Offline mode;
    only on computers with 16 GB of memory or more. Once installed, Sanad switches to them.
  - No need to run "Sanad - repair setup" any more for this. Not available in Offline mode (nothing is downloaded).

### 0.3.15

- **Professional Toolkit: the right articles, and only those.**
  - **Each issue of the case is searched on its own**, in the words the law uses for it (for an unpaid car price:
    the buyer's duty to pay the price, formal notice to the debtor, damages for late performance), not only with the
    words of the story. Every issue gets its share of the articles.
  - **Weak matches are dropped:** an article far below the best one for its own search (a word match, like the off-plan
    property articles for a car sale) is no longer given to the model.
  - **The source list shows only the articles the result relies on**; the header says how many other articles the
    search found and set aside.

### 0.3.14

- **A small model to sort the results, for computers that use Cloudflare.** In the setup window, the Cloudflare option now
  has **Also install a small model that sorts the results by meaning** (ticked by default, about 1 GB). It is a
  multilingual model (mMiniLM, trained on 14 languages including Arabic) that runs on an ordinary laptop, offline too,
  and puts the most relevant articles first; without it the results are sorted by keywords. **Sanad - repair setup**
  adds or removes it later; **API keys → Search by meaning** shows which one is in use.

### 0.3.13

- **Choose how Sanad searches by meaning before anything is downloaded.** The first start now checks the computer's
  memory:
  - **Less than 16 GB:** Sanad uses **Cloudflare Workers AI** for search by meaning and does not install the local
    models (about 2.5 GB to download instead of 7 GB, and much lighter on memory).
  - **16 GB or more:** you choose **Install the models on this computer** or **Cloudflare Workers AI**.
- **Cloudflare account:** with Cloudflare, open **API keys → Search by meaning** and enter your account ID and an API
  token (Workers AI permission); **Test** checks it. A reminder appears until it is set. It uses the same bge-m3 model as
  the law pack's vectors, so no new law pack is needed. Only the masked search text is sent and every call is in the
  outbound log; Offline mode searches by keywords only.
- **Switch later** with **Sanad - repair setup** in the Start menu.

### 0.3.12

- **Dismissal questions: the figures for your years of service.** "Dismissed after 8 years" now gets the severance in
  hours of wage and the damages in months of wage, computed by code from the Labour Code articles in the law pack
  (e.g. 5 × 96 + 3 × 144 hours; 8 × 1.5 = 12 months, within the cap), with the condition each depends on. Multiply by
  your wage for the amounts.
- **The decisive articles are searched too.** For a dismissal, Sanad also looks for the disciplinary procedure, who must
  prove the reason for the dismissal, and the time limit to sue, even when your question does not mention them. When the
  law makes the employer prove the reason, the answer now says so plainly instead of "the facts do not show it".
- **Shorter plan.** "What you can do now" no longer repeats the answer: each step says what to do, where, with which
  papers and by when.
- **Fixed:** the Download menu of a document went off the edge of the panel in Arabic.

### 0.3.11

- **Fixed: downloading a document did nothing.** In the Windows app, the download buttons of a document (Word, PDF,
  Markdown…) now open Windows' "Save as" window, save the file where you choose and show it in its folder. On Android the
  file goes to **Downloads/Sanad** and opens; on both, the app now says where the file was saved.
- **Android:** "Print / PDF" on the consultation sheet now opens Android's print screen (choose "Save as PDF").

### 0.3.10

- **Web research removed.** The compass button next to Thinking is gone: the official websites block automated
  searches, so it returned nothing useful. Answers rely on the law pack and the court rulings, as before; nothing is sent
  to a search engine.

### 0.3.9

- **The end of an answer is now a plan built from everything Sanad found.** When you describe your own situation,
  "What you can do now" brings together the law, the time limits, the similar Court of Cassation rulings and what is still
  unknown:
  - **What the Court of Cassation decided in similar cases:** one or two plain sentences, each naming its ruling.
  - **The steps, in order:** the most urgent first (a running time limit, keeping proof), each citing its articles and,
    where it helps, a ruling.
  - **What could change the answer:** the facts you did not give that matter (type of contract, reason given…).
- **Time limits:** before writing the plan, Sanad also searches the same laws for their time limits and limitation
  periods, so the most urgent step can give the deadline with its article.
- **Better rulings:** rulings that apply the same articles as the answer come first, and each card says which article it
  applies. In Citizen mode the rulings open from a card («قرارات محكمة النقض») instead of filling the answer; Pro Lawyer
  mode keeps them in the answer.
- Every point is checked in code: a sentence or step may only name the articles and rulings it was given, and a number
  that none of them contains removes it. Empty "where" or "time limit" lines are no longer shown.

### 0.3.8

- **Fixed: the window showed `{"detail":"Not Found"}`** when another Sanad backend was already running on port 8765
  (for example `legalrag` started by hand for the web version). The app now uses its own backend on a free port in that
  case, and its page always talks to its own backend.
- When the practical steps cannot be written, the answer now says so in one line.

### 0.3.7

_(Removed in 0.3.10.)_

- **Web research (the compass button next to Thinking) now works, and is off by default.** When you turn it on, Sanad
  also searches official Moroccan websites (SGG, Adala, CSPJ, Parliament, Constitutional Court…) and lists the pages it
  finds under the answer, apart from the law: they are links to open, not used to write the answer. Only a short query
  made from the masked question is sent (names removed; nothing is sent if an ID card or phone number is still in it),
  and each search appears in the outbound log. Not available in Offline mode.

### 0.3.6

- **API keys in Offline mode:** online providers (OpenAI, Anthropic, others) are shown greyed out as "Disabled in Offline
  mode" and can no longer be tested, edited or selected; only a local model can be added and chosen. The button on a
  local model now reads "Use in Offline mode" / "Used in Offline mode".

### 0.3.5

- **One law pack on disk:** updating the law pack no longer keeps the old one as `previous.db`. The copy left by earlier
  versions is deleted at the next start, which frees about 2 GB.

### 0.3.4

- The titles of "What you can do now" and "Similar Court of Cassation rulings" are now on their own line.

### 0.3.3

- **What you can do now:** when you describe your own situation, the answer now ends with practical steps in the order to
  take them: what to do, where, which papers to prepare, within which time limit, and when to see a professional. On
  Windows every step is checked: it can only cite the articles of the answer, and a step giving a time limit or a number
  that no cited article contains is removed. A general question about the law gets no such section. (Windows and Android.)

### 0.3.2

- **Similar court rulings under every answer:** once the court rulings are downloaded (Professional Toolkit →
  Download court rulings), each answer ends with the closest Court of Cassation rulings: number, date, chamber, outcome,
  the principle and a link to the PDF, plus how the most similar rulings were decided. They are shown apart from the law,
  as an aid to interpretation, and searched on this computer only (nothing is sent).

### 0.3.1

- **Court rulings download:** the Professional Toolkit now offers **Download court rulings** (about 26,000 Court of
  Cassation decisions, 2008–2025). The file is checked (SHA-256) before it is installed; **Update** appears when a newer
  set is published. Stopped downloads continue where they left off.
- **Offline mode with a local model:** in API keys, add a **Local model** (Ollama or LM Studio, found automatically) and
  pick it for Offline mode: answers and the toolkit then run entirely on this computer.
- **Fixed:** in Hybrid mode the toolkit, the guides and the contract check were refused by the privacy gateway.
- Rulings now show every outcome (cassation, rejected, inadmissible, lapsed, withdrawn, reversed, affirmed, corrected).

### 0.3.0

Professional Toolkit (Pro Lawyer mode):

Switch the sidebar's audience button to **Pro Lawyer**, then open **Professional Toolkit**:

- **AI Courtroom**: Lawyer A builds your client's case, Lawyer B attacks it, and an independent judge weighs both: the
  issues and which side each favours, risks, what to do, and an estimated chance of success.
- **Case Analyzer**: the legal issues of a file, the law in force on the date, what similar rulings decided and which
  arguments won or lost there.
- **Jurisprudence Finder**: comparable Court of Cassation rulings with their outcome and accepted or rejected grounds.
- 24 tools for lawyers, judges and researchers, notaries, company legal departments and judicial officers (defence
  memorandum, contract review, appeal grounds, comparing decisions, inheritance checklist, compliance, notices,
  execution checklist and more).

Every point cites its articles and rulings; citations the model invents are removed. On Windows the text is masked
before it is sent and shown to you first. Court rulings appear once the rulings database is installed; until then the
tools rely on the law alone.
