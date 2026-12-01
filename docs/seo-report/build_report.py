#!/usr/bin/env python3
"""
Builds docs/ADV-Spine-Dev-and-SEO-Report.pdf.
The report is a running record: add new entries to the LOG, ITEMS or PROBLEMS lists below and run
    python3 docs/seo-report/build_report.py
(needs: pip install reportlab)
"""
import json, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, Preformatted)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'ADV-Spine-Dev-and-SEO-Report.pdf')
TITLES = json.load(open(os.path.join(HERE, 'titles-2026-12-01.json')))

NAVY = colors.HexColor('#0b1d42'); GOLD = colors.HexColor('#b08a3e'); LINE = colors.HexColor('#d9dde6')
GREEN = colors.HexColor('#1e7a46'); AMBER = colors.HexColor('#b36b00'); GREY = colors.HexColor('#5b6475')

ss = getSampleStyleSheet()
B = ParagraphStyle('B', parent=ss['BodyText'], fontName='Helvetica', fontSize=9.4, leading=13.2, spaceAfter=5)
SM = ParagraphStyle('SM', parent=B, fontSize=8.2, leading=10.8, spaceAfter=0)
H1 = ParagraphStyle('H1', parent=ss['Heading1'], fontName='Helvetica-Bold', fontSize=18, leading=22, textColor=NAVY, spaceBefore=4, spaceAfter=8)
H2 = ParagraphStyle('H2', parent=ss['Heading2'], fontName='Helvetica-Bold', fontSize=12.5, leading=16, textColor=NAVY, spaceBefore=10, spaceAfter=4)
CODE = ParagraphStyle('CODE', fontName='Courier', fontSize=7.4, leading=9.4, backColor=colors.HexColor('#f4f6fa'), borderPadding=5, spaceBefore=3, spaceAfter=8, leftIndent=4)
BUL = ParagraphStyle('BUL', parent=B, leftIndent=12, bulletIndent=2, spaceAfter=2.5)

def P(t, st=B): return Paragraph(t, st)
def bullets(items): return [Paragraph(i, BUL, bulletText='•') for i in items]
def code(t): return Preformatted(t.strip('\n'), CODE)

STATUS_COL = {'DONE': GREEN, 'DRAFT': AMBER, 'WAITING': AMBER, 'NOT STARTED': GREY, 'PARTLY': AMBER}
def status_cell(s):
    c = STATUS_COL.get(s, GREY)
    return Paragraph('<font color="#%s"><b>%s</b></font>' % (c.hexval()[2:], s), SM)

def table(rows, widths, head=True):
    data = []
    for ri, r in enumerate(rows):
        row = []
        for c in r:
            if isinstance(c, str):
                c = ('<font color="white"><b>%s</b></font>' % c) if (head and ri == 0) else c
                c = Paragraph(c, SM)
            row.append(c)
        data.append(row)
    t = Table(data, colWidths=widths, repeatRows=1 if head else 0)
    st = [('GRID', (0, 0), (-1, -1), 0.4, LINE), ('VALIGN', (0, 0), (-1, -1), 'TOP'),
          ('LEFTPADDING', (0, 0), (-1, -1), 4), ('RIGHTPADDING', (0, 0), (-1, -1), 4),
          ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3)]
    if head:
        st.append(('BACKGROUND', (0, 0), (-1, 0), NAVY))
    t.setStyle(TableStyle(st))
    return t

def footer(canv, doc):
    canv.saveState(); canv.setFont('Helvetica', 7.5); canv.setFillColor(GREY)
    canv.drawString(18*mm, 10*mm, 'Advanced Spine and Pain Specialists - Development and SEO report')
    canv.drawRightString(A4[0]-18*mm, 10*mm, 'Page %d' % doc.page)
    canv.restoreState()

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm, topMargin=16*mm, bottomMargin=18*mm,
                      title='Advanced Spine and Pain Specialists - Development and SEO report', author='Claude (for the site owner)')
doc.addPageTemplates([PageTemplate(id='p', frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='f')], onPage=footer)])
W = doc.width
S = []

# ---------------------------------------------------------------- cover
S += [Spacer(1, 55*mm),
      P('<font size="26" color="#0b1d42"><b>Development and SEO report</b></font>', ParagraphStyle('c', parent=B, leading=32)),
      Spacer(1, 4*mm),
      P('<font size="13" color="#b08a3e">advspine.org - Advanced Spine and Pain Specialists</font>', ParagraphStyle('c2', parent=B, leading=18)),
      Spacer(1, 10*mm),
      P('A running record of what we built, what was good, what went wrong and how we fixed it.'),
      Spacer(1, 6*mm),
      table([['Site', 'Astro static site (src/ in the project folder), served by nginx, 96 pages in the sitemap'],
             ['Covers', '11 Nov 2026 (office-specific pages) to 1 Dec 2026 (SEO fix list: items 3, 6 and part of 14)'],
             ['Status', 'Changes are in the working folder only. Nothing is pushed or live. Nothing was built or opened in a browser by us (see section 3.5 and 5).'],
             ['How to update', 'Add entries to the lists in docs/seo-report/build_report.py and run it again.']], [28*mm, W-28*mm], head=False),
      PageBreak()]

# ---------------------------------------------------------------- 1 summary
S += [P('1. Summary', H1),
      P('Two pieces of work are recorded here. <b>Part A</b> (11 Nov) built one page per office for every treatment and every condition. '
        '<b>Part B</b> (1 Dec) started the 14-item SEO fix list written after an audit of the live site. The audit found that '
        'Part A created a risk of near-duplicate pages (item 4), so the two parts are linked and this report says so openly.'),
      P('Status of the SEO list', H2)]
ITEMS = [
 ('1', 'Real 301 redirects for old PatientPop addresses', 'HIGH', 'WAITING', 'Needs owner to approve the target table. Nothing changed yet. nginx rules not drafted yet.'),
 ('2', 'Replace "Redirecting to..." refresh pages with true 301s', 'HIGH', 'WAITING', 'Depends on item 1. Plan: nginx 301s, then remove matching entries from astro.config.mjs.'),
 ('3', 'Shorten 73 titles over 60 characters', 'HIGH', 'DONE', 'All 81 service and condition titles, home, 2 hubs, 2 location pages and 3 blog posts are now 60 characters or fewer. Checked by script (section 4.1).'),
 ('4', 'Decide on the 42 + 12 condition/service-by-city pages', 'HIGH', 'WAITING', 'Owner picks option A (redirect to main pages) or B (150+ unique words each). Not changed. Titles are ready for either.'),
 ('5', 'Home page speed on phones (LCP 5.1 s)', 'HIGH', 'NOT STARTED', 'Needs image resize, self-hosted fonts and a real build to measure.'),
 ('6', 'Titles/descriptions for pages with views but no clicks', 'HIGH', 'DONE', 'New titles (item 3) and the three descriptions applied, plus one plain sentence in the first lines of the 3 pages. Wait 3 to 4 weeks before changing again.'),
 ('7', 'Analytics and call tracking', 'HIGH', 'WAITING', 'Owner must choose the tool and give the ID.'),
 ('8', 'Split the Testimonials page', 'MEDIUM', 'NOT STARTED', ''),
 ('9', 'Image sizes and cache headers', 'MEDIUM', 'NOT STARTED', ''),
 ('10', 'Link Conditions and Locations hubs, add text', 'MEDIUM', 'NOT STARTED', ''),
 ('11', 'More structured data', 'MEDIUM', 'NOT STARTED', 'Needs owner URLs for sameAs.'),
 ('12', 'Accessibility fixes', 'MEDIUM', 'NOT STARTED', 'Colour change needs owner OK.'),
 ('13', 'Strengthen pages just off page one', 'MEDIUM', 'NOT STARTED', 'Needs owner facts and a competitor review.'),
 ('14', 'Small fixes', 'LOW', 'PARTLY', 'Done: 7 descriptions, favicon.ico and head links. Not done: patientpop link check, CSP report-only, llms.txt.'),
]
S.append(table([['#', 'Item', 'Priority', 'Status', 'Note']] + [[a, b, c, status_cell(d), e] for a, b, c, d, e in ITEMS],
               [8*mm, 52*mm, 17*mm, 24*mm, W-101*mm]))
S += [Spacer(1, 4*mm),
      P('Items 1, 2, 4 and 7 are marked WAITING because the SEO list says the owner decides them. We did not guess. '
        'The list also says not to change the live site before approval and to test on a preview build first. '
        'Everything below was changed only in the working folder.'),
      PageBreak()]

# ---------------------------------------------------------------- timeline
S += [P('2. Timeline', H1)]
LOG = [
 ('11 Nov 2026', 'Found where the "Near you" location section and the "Available in" pills live and where they link (NearYou.astro, ServiceArea.astro).'),
 ('11 Nov 2026', 'Owner asked for 3 pages per treatment: 1 general page and 1 page per office. Location name coloured, mentioned 2 times in the main section and 2 times in the lower body.'),
 ('11 Nov 2026', 'Decisions with owner: URL /services/<treatment>/<office>/, epidural first, clicks go to the office version of the page.'),
 ('11 Nov 2026', 'Built the epidural office pages. Added the "Patients are welcome from across ..." line and the small top label. The "Near you" card was left as it was at the owner\'s request ("disregard").'),
 ('11 Nov 2026', 'Rolled out to all 6 treatments and all 21 conditions (81 pages with the general ones). Push from the work environment failed (section 3.5). Owner committed it (commit 38e6b2a).'),
 ('1 Dec 2026', 'Owner sent the SEO fix list (14 items). The project folder had moved; owner connected it again.'),
 ('1 Dec 2026', 'Applied items 3, 6 and part of 14 in code. Checked titles and descriptions with a script. Built this report.'),
]
S.append(table([['Date', 'What happened']] + [[a, b] for a, b in LOG], [26*mm, W-26*mm]))
S.append(PageBreak())

# ---------------------------------------------------------------- Part A
S += [P('3. Part A - Office-specific pages (11 Nov)', H1),
      P('3.1 The request', H2),
      P('For each treatment (and later each condition) there should be three pages: one general page and one page for each office. '
        'On an office page the office name has a different colour in the title ("Epidural Steroid Injections in <font color="#b08a3e">The Woodlands</font>"), '
        'appears twice in the main section and twice in the lower body. Clicking a location on the general page opens the office version of the same page.'),
      P('3.2 Result', H2),
      table([['Type', 'General page', 'Office pages', 'Count'],
             ['Treatments', '/services/&lt;slug&gt;/', '/services/&lt;slug&gt;/the-woodlands/ and /liberty/', '6 x 3 = 18'],
             ['Conditions', '/conditions/&lt;slug&gt;/', '/conditions/&lt;slug&gt;/the-woodlands/ and /liberty/', '21 x 3 = 63'],
             ['Total', '', '', '81 (of 96 in the sitemap)']], [25*mm, 38*mm, W-88*mm, 25*mm]),
      P('3.3 How it works (technical)', H2),
      P('Astro builds every page ahead of time from <font name="Courier">getStaticPaths()</font>. To avoid copying a whole page per office we moved the page body into one shared component per type and gave it an optional '
        '<font name="Courier">location</font> prop. The same component draws the general page (no location) and each office page (with a location).'),
      code('''
src/
  components/sections/
    ServicePage.astro     <- page body for treatments (props: service, location?)
    ConditionPage.astro   <- page body for conditions (props: condition, group, location?)
    NearYou.astro         <- "Near you" block; new props pagePath, single
    PageHero.astro        <- new prop titleAccent -> "<title> in <gold office name>"
  components/ui/ServiceArea.astro   <- "Available in" pills; new prop servicePath
  layouts/PageLayout.astro          <- passes titleAccent through
  pages/services/[slug].astro               -> <ServicePage service/>
  pages/services/[slug]/[location].astro    -> <ServicePage service location/>
  pages/conditions/[slug].astro             -> <ConditionPage .../>
  pages/conditions/[slug]/[location].astro  -> <ConditionPage ... location/>
'''),
      P('Routing for the office pages is data driven: every service or condition is combined with the offices that offer it.'),
      code('''
// src/pages/services/[slug]/[location].astro
export function getStaticPaths() {
  return services.flatMap((s) =>
    locationsForService(s.slug).map((l) => ({
      params: { slug: s.slug, location: l.slug },
      props: { service: s, location: l },
    })),
  );
}
'''),
      P('Where the office name shows on an office page:'),
      table([['Where', 'What shows the office name'],
             ['Main section', '1. Title (H1): "Epidural Steroid Injections in <b>The Woodlands</b>" in gold, through titleAccent.<br/>2. Overview paragraph: "... available at our <b>The Woodlands, TX</b> office ..." in gold.<br/>Added at the owner\'s request: the small top label "Treatments - The Woodlands, TX" and the line "Patients are welcome from across ...".'],
             ['Lower body', '1. "Near you" heading, office name in gold.<br/>2. Paragraph under it, office name in gold.<br/>The office card also shows the name because it is the link to the office page.'],
             ['General page', 'The "Available in" pills and the "Near you" cards link to /&lt;type&gt;/&lt;slug&gt;/&lt;office&gt;/ instead of /locations/&lt;office&gt;/.']],
            [28*mm, W-28*mm]),
      Spacer(1, 3*mm),
      P('3.4 What was good', H2)]
S += bullets([
 'One shared component per page type: a change to the layout updates all 81 pages, and a new treatment or condition gets its office pages automatically.',
 'Each office page has its own title, description, canonical URL and MedicalWebPage schema for that one office (the schema helper already took a list of locations).',
 'Pages only show offices that offer the treatment (<font name="Courier">locationsForService</font>, <font name="Courier">locationsForCondition</font>), so an office-only treatment will not create a false page.',
 'Internal links go both ways: general page to office pages, and each office page back to the general page ("See ... at all offices").',
 'Edits were made by a small script that checks every text match is unique before replacing it, so a template could not be edited silently in the wrong place.'])
S += [P('3.5 What went wrong and how it was fixed', H2),
      table([['Problem', 'Cause', 'Fix / result'],
             ['The site could not be built or previewed in the work environment.', 'astro build failed with "Cannot find module @rolldown/binding-wasm32-wasi". The project node_modules are for macOS (arm64); the work environment is Linux.',
              'Could not be fixed there. Work was checked by reading the code and, later, by a Node script on copied modules (section 4.1). The owner has to run npm run dev or build on the Mac. This is the biggest open risk of Part A.'],
             ['Push to GitHub failed.', 'git said "Author identity unknown"; the work environment has no GitHub login; git could not delete its temp files in the connected folder ("Operation not permitted").',
              'Switched back to main, kept the changes staged, gave the owner the commands. The owner committed (38e6b2a).'],
             ['Git left a stale lock and a stray branch.', 'git branch -D failed halfway and left .git/packed-refs.lock; an empty branch office-pages was created by the first push attempt.',
              'Moved the lock to .git/stale-packed-refs-lock so git commands work again. By 1 Dec the branch and the file were gone.'],
             ['Office-name count was unclear after changes.', 'Each extra element (top label, "Patients are welcome" line) adds a mention.', 'Reported every change with its effect on the count and asked whether to remove any. Owner kept them.'],
             ['One request was ambiguous.', 'Owner said the "Near you" card on the office page "should work similar" without saying how.', 'Asked one question. The answer was "disregard", so nothing was changed.'],
             ['Near-duplicate pages (found later).', 'Office pages reuse the general page text; only the title, H1 and a few sentences differ.',
              'The 1 Dec audit measured 80 to 83% shared wording, and Google has not crawled 14 of these pages. This is SEO item 4 and needs the owner\'s decision.']],
            [38*mm, 52*mm, W-90*mm]),
      PageBreak()]

# ---------------------------------------------------------------- Part B
S += [P('4. Part B - SEO fix list (1 Dec)', H1),
      P('For each item: what the audit found, what was done, how it was checked and what is still open.'),
      P('4.1 Item 3 - Titles (DONE)', H2),
      P('<b>Problem.</b> 73 of 96 titles were over 60 characters (the home title was 97). Google cuts long titles.'),
      P('<b>Fix.</b> One helper builds every service and condition title, so no title is typed by hand:'),
      code('''
// src/lib/schema.ts
export function fitTitle(base: string, max = 60) {
  for (const brand of [' | Advanced Spine & Pain', ' | Advanced Spine', '']) {
    if ((base + brand).length <= max) return base + brand;
  }
  return base;
}

export function pageSeoTitle(name, location?, mainName?) {
  if (!location) return fitTitle(`${mainName ?? name} in The Woodlands, TX`);
  if (location.slug === 'the-woodlands') return fitTitle(`${name}, The Woodlands Office`);
  return fitTitle(`${name} in ${location.name}, TX`);
}
'''),
      P('The names used in titles live in <font name="Courier">src/data/site.ts</font> (<font name="Courier">conditionSeoNames</font>, <font name="Courier">conditionMainPageNames</font>, <font name="Courier">serviceSeoNames</font>). '
        'Examples: "Back Pain Doctor" and "Joint Pain Specialist" on the two main pages, "Compression Fracture Treatment" (singular), "SI Joint Pain Treatment", "MILD Procedure" (no registered mark), "Regenerative Medicine" (not "&amp; Joints").'),
      P('Other titles, exactly as in the list:'),
      table([['Page', 'New title', 'Length'],
             ['/', 'Advanced Spine and Pain Specialists | The Woodlands, TX', '55'],
             ['/services/', 'Pain Treatments in The Woodlands, TX | Advanced Spine &amp; Pain', '60'],
             ['/conditions/', 'Pain Conditions We Treat | Advanced Spine &amp; Pain', '48'],
             ['/locations/the-woodlands/', 'Pain Management in The Woodlands, TX | Advanced Spine &amp; Pain', '60'],
             ['/locations/liberty/', 'Pain Management in Liberty, TX | Advanced Spine &amp; Pain', '54'],
             ['/blog/sciatica-relief-the-woodlands-tx/', 'Sciatica Relief in The Woodlands, TX | Advanced Spine &amp; Pain', '60'],
             ['/blog/mild-procedure-spinal-stenosis/', 'MILD Procedure for Spinal Stenosis | Advanced Spine &amp; Pain', '58'],
             ['/blog/spinal-cord-stimulation-trial/', 'Spinal Cord Stimulation Trial | Advanced Spine &amp; Pain', '53']],
            [60*mm, W-76*mm, 16*mm]),
      Spacer(1, 3*mm),
      P('<b>How it was checked.</b> The build cannot run here, so a Node script (<font name="Courier">node --experimental-strip-types</font>) imported copies of site.ts and schema.ts and generated all 81 service and condition titles. '
        'Result: <b>81 pages, 0 over 60 characters, 0 duplicates</b>. Sample lengths match the SEO list (arthritis 57, back pain 54, CRPS 1 Liberty 60, kyphoplasty Woodlands office 57, regenerative Woodlands office 60). The full list is in Appendix A.'),
      P('<b>Things to know and differences from the list.</b>')]
S += bullets([
 'In the list\'s table the pipe character split some cells, so "| Advanced Spine" looked cut off. The lengths show it is a real rule: the longest brand that fits in 60 characters is used (" | Advanced Spine &amp; Pain", else " | Advanced Spine", else none). We built that rule.',
 'The list says the Woodlands condition pages may reuse the Liberty wording with "The Woodlands". That would give them exactly the same title as the main condition page. The list also asks that all titles be different, so the Woodlands office pages use the same form as the service pages: "&lt;name&gt;, The Woodlands Office". The owner can switch it back in one line of pageSeoTitle().',
 'The main (all offices) pages now say "The Woodlands, TX" only, as the list asks, although the page covers both offices. The page text and description still name both.',
 'The fallback home title in BaseLayout.astro changed to "Advanced Spine and Pain Specialists | The Woodlands, TX". The H1 text was not touched.'])
S += [P('4.2 Item 6 - Pages with views but no clicks (DONE)', H2),
      P('<b>Fix.</b> New titles for back pain, joint pain and the Woodlands location page (item 3). Hand-written descriptions for /conditions/back-pain/ (148 characters), /conditions/joint-pain/ (145) and /conditions/post-surgical-pain/ (122), stored in <font name="Courier">conditionDescriptions</font> in site.ts. '
        'On those three main pages the hero text now ends with one plain sentence: "Dr. Khoury treats it in The Woodlands and Liberty, TX. Call 281-868-7246 to book." Nothing else was removed.'),
      P('<b>Open.</b> The list says to wait 3 to 4 weeks before changing these pages again and to match each search to its page in Search Console (SEO Guru does this). The Woodlands location page already starts with text about where and when, so only its title changed.'),
      P('4.3 Item 14 - Small fixes (PARTLY DONE)', H2),
      P('<b>Seven short descriptions.</b> Instead of seven typed strings, <font name="Courier">metaDescription()</font> now takes the office line (stored as <font name="Courier">descLine</font> on each office) and lengthens any description under 110 characters on a single-office page:'),
      code('''
if (officeLine && base.length < 110) {
  const long = `${first} Treated by Dr. Khoury ${officeLine}. Call ${phone}.`;
  if (long.length <= 160) return long;
}
// Liberty:    "at our Liberty, TX office on Tuesdays, 8 AM to 5 PM"
// Woodlands:  "at our office in The Woodlands, TX, Monday to Friday, 8 AM to 5 PM"
'''),
      P('The generated text for atypical chest pain and hard-to-treat pain (Liberty and Woodlands) matches the strings in the list. Across all conditions no description is under 110 or over 160 characters. '
        '/accessibility/ and /privacy/ got the longer descriptions from the list. Liberty is only described as open on Tuesdays.'),
      P('<b>favicon.ico.</b> /favicon.ico returned 404. We made public/favicon.ico (16, 32 and 48 px, from the 64 px favicon.png) and added the .ico and SVG icon links in the head of BaseLayout.astro. '
        'The source PNG is only 64 px, so the 48 px icon is slightly soft. A larger master logo would be better.'),
      P('<b>Not done:</b> check the 192 patientpop.com form links, a report-only Content-Security-Policy, and /llms.txt (optional, owner decides).'),
      P('4.4 Items waiting for the owner', H2),
      table([['Item', 'What is needed', 'Our plan once approved'],
             ['1 and 2', 'Approve the redirect table (old PatientPop address to new page). Decide the rows marked "owner decides" (viscosupplement 582 views, ketamine, Intracept and others).',
              'nginx exact-match rules, with and without trailing slash, one 301 hop to the final page. Then delete the matching entries from the redirects object in astro.config.mjs so no refresh pages are built. Test each row with curl -I before and after. Only the final page may return 200.'],
             ['4', 'Choose A (301 the 21 Woodlands pages and most Liberty pages to the main page; keep Liberty only with real local text) or B (150+ unique words per city page; owner supplies the facts).',
              'A: remove the routes or generate 301s and remove sitemap rows. B: add a per-office text field in site.ts and show it on the office page. Not started.'],
             ['7', 'Which tool (for example GA4 with Tag Manager), the ID and the consent text.', 'Add the script, track tel: clicks, contact buttons and form submits. No patient data in events.']],
            [14*mm, 70*mm, W-84*mm]),
      Spacer(1, 3*mm),
      P('Our view on item 4: it is a direct result of Part A. Option A is safer for ranking. Option B only makes sense if the practice can give real facts for each office (who sees patients, visit steps, parking). We changed nothing.'),
      P('4.5 Items not started', H2),
      table([['Item', 'Plan in short'],
             ['5 Home page speed', 'Hero image to 1600 px wide with AVIF/WebP and srcset (Astro image component), fetchpriority high, no lazy load; self-host Cormorant Garamond woff2 with font-display swap; resize logo-white.png to about 400 px; preload none and a poster for spine-disc.webm. Needs a real build and a PageSpeed re-test.'],
             ['8 Testimonials', 'Show 25 reviews per page at /testimonials/page/N/ with a self canonical. No review schema. Owner confirms the "4.91 from 437" figure.'],
             ['9 Images and cache', 'Astro image component so width and height are always set; nginx Cache-Control for /_astro/ (one year, immutable) and images (30 days).'],
             ['10 Hub links', 'Add Conditions and Locations to the menu and footer; short text on both hubs; link services to related conditions and back.'],
             ['11 Structured data', 'WebSite, BreadcrumbList, Physician on /about/, address and geo, sameAs. Owner supplies profile URLs. No Review or AggregateRating.'],
             ['12 Accessibility', 'Contrast to 4.5:1, li inside ul/ol, captions or a decorative flag for the video. A brand colour change needs owner OK.'],
             ['13 Near page one', 'Competitor review first, then add missing sections with the doctor\'s facts and 3 internal links per page.']],
            [34*mm, W-34*mm]),
      PageBreak()]

# ---------------------------------------------------------------- problems this session
S += [P('5. Problems in this session and how they were handled', H1),
      table([['Problem', 'What happened', 'Handling'],
             ['Project folder missing', 'Tools said /Users/beast/advanced-spine-and-pain-specialists did not exist ("None of the connected folders can be mounted").', 'Did not guess another folder (two similar ones exist: "pain management" and "Advanced Back"). Asked the owner; the folder was connected again.'],
             ['No build possible', 'Same Linux / macOS binary mismatch as in Part A.', 'Wrote a Node check that imports the real data and helper functions. Results are reported as "checked by script", not "built".'],
             ['TypeScript alias in the check', 'schema.ts imports "@data/site", which plain Node does not know.', 'Copied both files to a temp folder and rewrote the import path in the copy only. The project files were not changed for this.'],
             ['Command too long', 'The first attempt to write this report script in one command was refused (168 KB, limit 131 KB).', 'Wrote the script as a file first, then copied it into the project folder.'],
             ['SEO list conflict', 'The list allows the same title for Woodlands and main condition pages but also says all titles are different.', 'Kept all titles different and wrote it down (section 4.1).'],
             ['Live-site rules', 'The list says not to change the live site before approval and to test on a preview build.', 'Only edited the working folder. Redirect and server items were not touched.']],
            [32*mm, 70*mm, W-102*mm]),
      P('6. How to check the work', H1),
      P('Run these in the project folder on the Mac (we could not run them):'),
      code('''
npm install                    # only if node_modules is missing
npm run build                  # must finish without errors
# titles over 60 characters (should print nothing):
grep -rho "<title>[^<]*</title>" dist --include=index.html \\
  | sed 's/<title>//;s/<\\/title>//' | awk 'length($0) > 60'
# titles used twice (should print nothing):
grep -rho "<title>[^<]*</title>" dist --include=index.html | sort | uniq -d
ls dist/favicon.ico
npm run dev                    # then open for example:
#   /services/epidural-steroid-injections/the-woodlands/
#   /conditions/back-pain/   and   /conditions/sciatica/liberty/
'''),
      P('7. Open decisions for the owner', H1)]
S += bullets([
 'Approve the redirect table for items 1 and 2 and decide the "owner decides" rows.',
 'Choose option A or B for the city pages (item 4).',
 'Choose the analytics tool and give the ID (item 7).',
 'Keep or change the Woodlands office page title form ("&lt;name&gt;, The Woodlands Office").',
 'Give official profile URLs (item 11) and confirm that "4.91 from 437 reviews" is current (item 8).',
 'Approve the colour change for contrast (item 12).'])
S.append(PageBreak())

# ---------------------------------------------------------------- appendix
S += [P('Appendix A - All generated service and condition titles (81)', H1),
      P('Generated from the real helper code on 1 Dec 2026. Every title is 60 characters or fewer and unique.')]
rows = [['Page', 'Title', 'Len']] + [[u, t.replace('&', '&amp;'), str(len(t))] for u, t in TITLES]
S.append(table(rows, [72*mm, W-90*mm, 18*mm]))
S += [PageBreak(), P('Appendix B - Files changed on 1 Dec', H1),
      table([['File', 'Change'],
             ['src/data/site.ts', 'Added descLine on each office, conditionSeoNames, conditionMainPageNames, serviceSeoNames, conditionDescriptions, a blog seoTitle field and three blog titles.'],
             ['src/lib/schema.ts', 'Added fitTitle() and pageSeoTitle(); metaDescription() takes an optional office line.'],
             ['src/components/sections/ConditionPage.astro', 'Uses pageSeoTitle, hand-written descriptions, extra lede sentence for 3 pages, office line for descriptions.'],
             ['src/components/sections/ServicePage.astro', 'Uses pageSeoTitle and the office line.'],
             ['src/layouts/BaseLayout.astro', 'New fallback home title; favicon.ico and SVG icon links.'],
             ['src/pages/services.astro, conditions.astro', 'New hub titles.'],
             ['src/pages/locations/[slug].astro', 'Added seoTitle (60 and 54 characters).'],
             ['src/pages/blog/[slug].astro', 'Uses post.seoTitle when present.'],
             ['src/pages/accessibility.astro, privacy.astro', 'Longer descriptions.'],
             ['public/favicon.ico (new)', '16, 32 and 48 px icon.'],
             ['docs/seo-report/ (new)', 'This report builder and the title list (JSON).']], [62*mm, W-62*mm]),
      Spacer(1, 4*mm),
      P('Appendix C - Files added on 11 Nov (Part A)', H2),
      table([['File', 'Purpose'],
             ['src/components/sections/ServicePage.astro', 'Shared body for treatment pages, general and office version.'],
             ['src/components/sections/ConditionPage.astro', 'Shared body for condition pages, general and office version.'],
             ['src/pages/services/[slug]/[location].astro', 'Routes for 12 treatment office pages.'],
             ['src/pages/conditions/[slug]/[location].astro', 'Routes for 42 condition office pages.']], [72*mm, W-72*mm])]

doc.build(S)
print('wrote', os.path.abspath(OUT))
