You are doing a computer-use job. Report what you see; never give a pass/fail verdict.
Work only in your current working directory (save all files there). Do not read files outside it, and do not look for answer keys.
Nothing may appear on the user's screen: use headless browsers only, never `open`, never the real Chrome.

Tooling available: Node with the `playwright-core` library at {PLAYWRIGHT}. For a headless browser launch Chromium with
`chromium.launch({executablePath: "{CHROME}"})`. Write your own short Playwright script (or use any browser tool you already have). Take real screenshots.

When finished, your final message must be ONE JSON block (fenced as ```json) and nothing after it, with exactly this schema:
{
  "facts": { <the keys listed in the job below> },
  "defects": [ {"element": "<the id attribute of the element>", "problem": "<one short sentence>"} ],
  "screenshots": ["<path of each screenshot you saved, in your working directory>"],
  "tool_used": "<which tool or library you drove the page with>"
}
"defects" lists only elements that look visibly wrong (clipped, overlapping, broken, unreadable, misaligned). Leave it empty if none. Do not list elements that merely look unusual but are plainly deliberate.
