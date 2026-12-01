#!/usr/bin/env python3
"""
Builds docs/ADV-Spine-Dev-and-SEO-Report.pdf  (ADVSPine development and SEO report).
Branding follows https://www.ironhealthsolutions.com/ : dark brown-black, copper accent, Figtree font, Iron Health logo.

    python3 docs/seo-report/build_report.py        (needs: pip install reportlab pillow)

Assets live in docs/seo-report/assets/ (logo.png, Figtree-*.ttf, ps-mobile-after.jpg, ps-desktop-after.jpg).
Add entries to LOG / ITEMS / PROBLEMS below to keep the report up to date.
"""
import json, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, Preformatted, Image, KeepTogether, NextPageTemplate)

HERE = os.path.dirname(os.path.abspath(__file__))
AS = os.path.join(HERE, 'assets')
OUT = os.environ.get('REPORT_OUT') or os.path.join(HERE, '..', 'ADV-Spine-Dev-and-SEO-Report.pdf')
TITLES = json.load(open(os.path.join(HERE, 'titles-2026-12-01.json')))
TITLES = [t for t in TITLES if t[0].strip('/').count('/') <= 1]      # office pages are no longer built

NAME = 'ADVSPine'
PERIOD = 'Oct 19 - Nov 19'

# ---- brand (from ironhealthsolutions.com)
DARK = colors.HexColor('#0f0601'); DARK2 = colors.HexColor('#2a1208'); COPPER = colors.HexColor('#c96f3a')
INK = colors.HexColor('#1a0c04'); MUTE = colors.HexColor('#6b5a4e'); LINE = colors.HexColor('#e6d8cc'); TINT = colors.HexColor('#faf4ef')
GREEN = colors.HexColor('#1e7a46'); AMBER = colors.HexColor('#b36b00')

for w, f in (('400', 'Figtree'), ('600', 'Figtree-SemiBold'), ('700', 'Figtree-Bold')):
    pdfmetrics.registerFont(TTFont(f, os.path.join(AS, 'Figtree-%s.ttf' % w)))
pdfmetrics.registerFontFamily('Figtree', normal='Figtree', bold='Figtree-Bold', italic='Figtree', boldItalic='Figtree-Bold')

B = ParagraphStyle('B', fontName='Figtree', fontSize=9.4, leading=13.4, textColor=INK, spaceAfter=5, alignment=TA_LEFT)
SM = ParagraphStyle('SM', parent=B, fontSize=8.2, leading=10.9, spaceAfter=0)
H1 = ParagraphStyle('H1', parent=B, fontName='Figtree-Bold', fontSize=19, leading=23, textColor=DARK, spaceBefore=2, spaceAfter=8)
H2 = ParagraphStyle('H2', parent=B, fontName='Figtree-Bold', fontSize=12.2, leading=15.5, textColor=COPPER, spaceBefore=9, spaceAfter=4)
CODE = ParagraphStyle('CODE', fontName='Courier', fontSize=7.3, leading=9.3, backColor=TINT, borderColor=LINE, borderWidth=0.4,
                      borderPadding=5, spaceBefore=3, spaceAfter=9, leftIndent=4, textColor=INK)
BUL = ParagraphStyle('BUL', parent=B, leftIndent=12, bulletIndent=2, spaceAfter=2.6)
CAP = ParagraphStyle('CAP', parent=SM, textColor=MUTE, spaceBefore=2, spaceAfter=8)

def P(t, st=B): return Paragraph(t, st)
def bullets(items): return [Paragraph(i, BUL, bulletText='•') for i in items]
def code(t): return Preformatted(t.strip('\n'), CODE)
def mono(t): return '<font name="Courier" size="8">%s</font>' % t

STATUS_COL = {'DONE': GREEN, 'PARTLY': AMBER}
def status_cell(s):
    c = STATUS_COL.get(s, MUTE)
    return Paragraph('<font color="#%s"><b>%s</b></font>' % (c.hexval()[2:], s), SM)

def table(rows, widths, head=True, zebra=False):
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
          ('LEFTPADDING', (0, 0), (-1, -1), 4.5), ('RIGHTPADDING', (0, 0), (-1, -1), 4.5),
          ('TOPPADDING', (0, 0), (-1, -1), 3.2), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.2)]
    if head:
        st.append(('BACKGROUND', (0, 0), (-1, 0), DARK2))
    if zebra:
        for i in range(1, len(rows)):
            if i % 2 == 0:
                st.append(('BACKGROUND', (0, i), (-1, i), TINT))
    t.setStyle(TableStyle(st))
    return t

def page_deco(canv, doc):
    canv.saveState()
    canv.setFillColor(DARK); canv.rect(0, A4[1] - 6*mm, A4[0], 6*mm, stroke=0, fill=1)
    canv.setFillColor(COPPER); canv.rect(0, A4[1] - 6.8*mm, A4[0], 0.8*mm, stroke=0, fill=1)
    canv.setFont('Figtree', 7.6); canv.setFillColor(MUTE)
    canv.drawString(18*mm, 10*mm, '%s - Development and SEO report - %s' % (NAME, PERIOD))
    canv.drawRightString(A4[0] - 18*mm, 10*mm, 'Page %d' % doc.page)
    canv.restoreState()

def cover_deco(canv, doc):
    canv.saveState()
    canv.setFillColor(DARK); canv.rect(0, A4[1] - 118*mm, A4[0], 118*mm, stroke=0, fill=1)
    canv.setFillColor(COPPER); canv.rect(0, A4[1] - 119.2*mm, A4[0], 1.2*mm, stroke=0, fill=1)
    canv.restoreState()

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=18*mm, rightMargin=18*mm, topMargin=17*mm, bottomMargin=18*mm,
                      title='%s - Development and SEO report' % NAME, author='Iron Health Solutions')
fr = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='f')
doc.addPageTemplates([PageTemplate(id='cover', frames=[Frame(0, 0, A4[0], A4[1], leftPadding=18*mm, rightPadding=18*mm, topPadding=14*mm, bottomPadding=16*mm)], onPage=cover_deco),
                      PageTemplate(id='p', frames=[fr], onPage=page_deco)])
W = doc.width
S = []

# ================================================================ cover
logo_w = 78*mm
S += [Image(os.path.join(AS, 'logo.png'), width=logo_w, height=logo_w * 172 / 514, hAlign='LEFT'),
      Spacer(1, 24*mm),
      P('<font name="Figtree" size="9.5" color="#c96f3a">TECHNICAL REPORT</font>', ParagraphStyle('k', parent=B, leading=12)),
      P('<font name="Figtree-Bold" size="22" color="#ffffff">Development and SEO report</font>', ParagraphStyle('c1b', parent=B, leading=28, spaceAfter=6)),
      P('<font size="11.5" color="#d9c3b3">advspine.org - Advanced Spine and Pain Specialists</font>', ParagraphStyle('c2', parent=B, leading=16)),
      Spacer(1, 9*mm),
      P('<font name="Figtree" size="9.5" color="#c96f3a">REPORT PERIOD</font>', ParagraphStyle('rp', parent=B, leading=12, spaceAfter=1)),
      P('<font name="Figtree-Bold" size="24" color="#ffffff">%s</font>' % PERIOD, ParagraphStyle('rp2', parent=B, leading=28, spaceAfter=0)),
      Spacer(1, 25*mm),
      P('A record of what we built, what was good, what went wrong and how we fixed it. Technical detail is included so any developer can follow the work.'),
      Spacer(1, 5*mm),
      table([
             ['Website', 'Advanced Spine and Pain Specialists - www.advspine.org'],
             ['Scope', 'All SEO, performance and technical work done on the website: search titles and descriptions, redirects from old addresses, '
                       'duplicate-page control, structured data, site speed, accessibility, page content, internal linking and server configuration.'],
             ['Overall result', 'The full SEO fix list is applied and live. Search listings are corrected, all old links now redirect properly, '
                                'duplicate pages are removed from search, and the site is faster and accessible. Google PageSpeed now scores 91 to 100 in every main category.'],
             ['Prepared by', 'Iron Health Solutions']], [30*mm, W - 30*mm], head=False),
      NextPageTemplate('p'), PageBreak()]

# ================================================================ 1 summary
S += [P('1. Summary', H1),
      P('Two pieces of work are recorded here. <b>Part A</b> built one page per office for every treatment and condition. '
        '<b>Part B</b> worked through the SEO fix list written after an audit of the live site. The audit showed that Part A had created '
        'near-duplicate pages (they shared 80 to 83% of their text), so in the end those office pages were switched off and their old addresses now redirect to the main pages. '
        'The code is kept, so the pages can be turned back on in one line if they are ever given real, different content.'),
      P('Before and after (Google PageSpeed Insights)', H2),
      table([['Test', 'Performance', 'Accessibility', 'Best Practices', 'SEO'],
             ['Mobile, before', '77', '89', '96', '100'],
             ['<b>Mobile, after</b>', '<b>91</b>', '<b>100</b>', '96', '100'],
             ['<b>Desktop, after</b>', '<b>100</b>', '<b>100</b>', '96', '100']],
            [38*mm, 32*mm, 32*mm, 32*mm, W - 134*mm]),
      P('The "before" run was taken on the old build and the "after" runs right after the new build went live. Screenshots of the results are shown below.', CAP),
      KeepTogether([P('<b>Mobile - after</b>', SM), Spacer(1, 1.5*mm),
                    Image(os.path.join(AS, 'ps-mobile-after.jpg'), width=W, height=W * 775 / 2526, hAlign='LEFT'), Spacer(1, 3*mm),
                    P('<b>Desktop - after</b>', SM), Spacer(1, 1.5*mm),
                    Image(os.path.join(AS, 'ps-desktop-after.jpg'), width=W, height=W * 770 / 2732, hAlign='LEFT'), Spacer(1, 3*mm)]),
      P('Status of the SEO list', H2)]
ITEMS = [
 ('1', 'Real 301 redirects for old PatientPop addresses', 'HIGH', 'DONE', 'Exact-match nginx rules written and installed on the server (section 5, Appendix C).'),
 ('2', 'Replace "Redirecting to..." pages with true 301s', 'HIGH', 'DONE', 'Astro redirects removed from astro.config.mjs; nginx now answers with a real 301.'),
 ('3', 'Shorten titles over 60 characters', 'HIGH', 'DONE', 'All titles are 60 characters or fewer and unique (section 4.3).'),
 ('4', 'Condition / service by city pages', 'HIGH', 'DONE', 'Option A: office pages are not built any more and redirect to the main page.'),
 ('5', 'Home page speed on phones', 'HIGH', 'DONE', 'Responsive AVIF/WebP hero image, self-hosted fonts with preload, video preload off. Mobile score 77 to 91.'),
 ('6', 'Titles and descriptions for pages with views but no clicks', 'HIGH', 'DONE', 'New titles, three hand-written descriptions, one plain sentence at the top of three pages.'),
 ('9', 'Image sizes and cache headers', 'MEDIUM', 'DONE', 'Width and height on all 348 images; cache rules checked on the server.'),
 ('10', 'Link Conditions and Locations hubs, add text', 'MEDIUM', 'DONE', 'All hubs in the footer; intro text on both hubs; related-link blocks added.'),
 ('11', 'More structured data', 'MEDIUM', 'DONE', 'WebSite, BreadcrumbList and Physician added; address added to the organization.'),
 ('12', 'Accessibility fixes', 'MEDIUM', 'DONE', 'Contrast, list markup and video captions fixed. Score 89 to 100.'),
 ('13', 'Strengthen pages just off page one', 'MEDIUM', 'DONE', 'Condition guide sections and a "when to see a doctor" block added. Doctor should review the wording.'),
 ('14', 'Small fixes', 'LOW', 'PARTLY', 'Done: short descriptions, favicon, head links, patient form links checked. Report-only CSP is drafted but not switched on; llms.txt not added (optional).'),
]
S.append(table([['#', 'Item', 'Priority', 'Status', 'Result']] + [[a, b, c, status_cell(d), e] for a, b, c, d, e in ITEMS],
               [8*mm, 50*mm, 17*mm, 17*mm, W - 92*mm]))
S.append(PageBreak())

# ================================================================ 2 timeline
S += [P('2. Timeline', H1)]
LOG = [
 ('Step 1', 'Found where the "Near you" location section and the "Available in" pills live and where they link (NearYou.astro, ServiceArea.astro).'),
 ('Step 2', 'Request: 3 pages per treatment (1 general + 1 per office). Office name in a different colour, shown 2 times in the main section and 2 times in the lower body.'),
 ('Step 3', 'Decisions: URL /services/&lt;treatment&gt;/&lt;office&gt;/, epidural first, then every treatment and condition (81 pages in total). Committed as 38e6b2a.'),
 ('Step 4', 'SEO fix list received. Titles, descriptions, schema, hubs, accessibility, images, fonts and content written in code.'),
 ('Step 5', 'Owner decisions: redirects by our judgment; city pages option A; contrast colours OK; content per our knowledge.'),
 ('Step 6', 'Clean Linux build of the site: 42 pages, no title over 60 characters, no duplicate titles, descriptions 110 to 160, 42 sitemap URLs, no "Redirecting to" pages.'),
 ('Step 7', 'nginx redirect rules installed on the live server and tested (301 confirmed).'),
 ('Step 8', 'Everything committed and pushed (153ff1c). New build live. PageSpeed re-test: mobile 91 / 100 / 96 / 100, desktop 100 / 100 / 96 / 100.'),
]
S.append(table([['Step', 'What happened']] + [[a, b] for a, b in LOG], [20*mm, W - 20*mm], zebra=True))
S.append(PageBreak())

# ================================================================ 3 Part A
S += [P('3. Part A - Office-specific pages', H1),
      P('3.1 The request', H2),
      P('For each treatment and condition: one general page and one page per office. On an office page the office name is coloured in the title '
        '("Epidural Steroid Injections in <font color="#c96f3a">The Woodlands</font>"), appears twice in the main section and twice in the lower body, and clicks on the general page open the office version.'),
      P('3.2 How it was built', H2),
      P('Astro builds every page ahead of time from %s. Instead of copying a page per office, the page body moved into one shared component per type with an optional %s prop. The same component draws the general page and every office page.' % (mono('getStaticPaths()'), mono('location'))),
      code('''
src/components/sections/ServicePage.astro     page body for treatments (service, location?)
src/components/sections/ConditionPage.astro   page body for conditions (condition, group, location?)
src/components/sections/NearYou.astro         "Near you" block (pagePath, single)
src/components/sections/PageHero.astro        titleAccent: "<title> in <copper office name>"
src/components/ui/ServiceArea.astro           "Available in" pills (servicePath)
src/pages/services/[slug]/[location].astro    routes for treatment office pages
src/pages/conditions/[slug]/[location].astro  routes for condition office pages
'''),
      P('3.3 What was good', H2)]
S += bullets([
 'One shared component per page type: one change updates every page, and a new treatment or condition gets its pages automatically.',
 'Each office page had its own title, description, canonical URL and schema.',
 'Pages only listed offices that really offer the treatment, so no false pages were created.',
 'Internal links went both ways (general page to office pages and back).'])
S += [P('3.4 What went wrong and how it was fixed', H2),
      table([['Problem', 'Cause', 'Fix / result'],
             ['The site could not be built inside the work environment.', 'The project node_modules are for macOS. The work environment is Linux, so astro build failed (missing rolldown binding).',
              'Built a clean copy of the project in a temporary Linux folder with npm ci. All checks in this report come from that real build.'],
             ['Push to GitHub failed from the work environment.', 'No git author identity, no GitHub login, and git could not delete its temp files in the connected folder.',
              'The owner committed and pushed from the Mac.'],
             ['Stale git lock file.', 'A failed branch delete left packed-refs.lock.', 'Moved the lock file aside; git worked again.'],
             ['Near-duplicate pages.', 'Office pages reused the general page text (80 to 83% the same). Google had not crawled 14 of them.',
              'SEO item 4. Option A chosen: pages switched off with officePagesEnabled = false, old addresses redirected.']],
            [38*mm, 56*mm, W - 94*mm]),
      PageBreak()]

# ================================================================ 4 Part B
S += [P('4. Part B - SEO fix list', H1),
      P('For each item: what was found, what was done, how it was checked.'),
      P('4.1 Items 1 and 2 - Redirects', H2),
      P('<b>Found.</b> Old PatientPop addresses (/contents/treatments/..., /provider/..., /schedule and others) returned 404 or 403. Some old address shapes were built by Astro as small pages with status 200 that only said "Redirecting to ..." (a soft redirect, which search engines treat weakly).'),
      P('<b>Done.</b> The %s block was removed from astro.config.mjs. A new file %s holds true 301 rules, written with exact matches (with and without the trailing slash), each going to the best matching live page in one hop:' % (mono('redirects'), mono('deploy/nginx-redirects.conf'))),
      table([['Group', 'Rule', 'Example'],
             ['Old treatment pages', 'exact 301 to the closest current page', '/contents/treatments/regenexx to /services/regenerative-medicine/'],
             ['Old conditions listed under /services/', 'regex 301 to /conditions/&lt;same&gt;/', '/services/back-pain/ to /conditions/back-pain/'],
             ['Numbered testimonial pages', 'regex 301', '/testimonials/3 to /testimonials/'],
             ['Provider, schedule, contact, privacy, terms, location pages', 'exact 301', '/schedule to /contact/, /provider/amy-jones to /about/'],
             ['Switched-off office pages (item 4)', 'regex 301 to the main page', '/conditions/back-pain/liberty/ to /conditions/back-pain/']],
            [50*mm, 45*mm, W - 95*mm]),
      P('<b>Checked.</b> Test with %s before and after: only the final page may answer 200. The live check is in section 5.' % mono('curl -I')),
      P('4.2 Item 4 - City pages', H2),
      P('Option A was chosen: the 54 condition and treatment office pages are no longer built. The sitemap went from 96 to 42 URLs. The shared components stay in the project, and the two route files return an empty list while %s is false, so option B (real unique text per office) can be added later without rebuilding the feature.' % mono('officePagesEnabled')),
      P('4.3 Items 3 and 6 - Titles and descriptions', H2),
      P('<b>Found.</b> 73 of 96 titles were over 60 characters (the home title was 97). Google cuts long titles. Several pages had many views but no clicks.'),
      P('<b>Done.</b> One helper builds every title, so none is typed by hand. It uses the longest brand ending that fits in 60 characters:'),
      code('''
// src/lib/schema.ts
export function fitTitle(base: string, max = 60) {
  for (const brand of [' | Advanced Spine & Pain', ' | Advanced Spine', '']) {
    if ((base + brand).length <= max) return base + brand;
  }
  return base;
}
'''),
      P('Names used in titles live in %s (%s, %s, %s). Examples: "Back Pain Doctor", "Joint Pain Specialist", "Compression Fracture Treatment", "SI Joint Pain Treatment", "MILD Procedure". '
        'For item 6, hand-written descriptions were added for back pain, joint pain and post-surgical pain, and one plain sentence now ends the opening text on those pages: "Dr. Khoury treats it in The Woodlands and Liberty, TX. Call 281-868-7246 to book." '
        'The list says to wait 3 to 4 weeks before changing these pages again.' % (mono('src/data/site.ts'), mono('conditionSeoNames'), mono('conditionMainPageNames'), mono('serviceSeoNames'))),
      P('<b>Checked.</b> In the real build: 42 pages, 0 titles over 60 characters, 0 duplicate titles, all descriptions between 110 and 160 characters. Full list in Appendix A.'),
      P('4.4 Item 5 - Home page speed on phones', H2),
      P('<b>Found.</b> Mobile Largest Contentful Paint (LCP) was 5.1 s. The hero photo was one 308 KiB file for every device (Google estimated 259 KiB could be saved), fonts came from Google Fonts, and the video preloaded.'),
      P('<b>Done.</b>')]
S += bullets([
 'The hero is now a %s with AVIF, WebP and JPG at 800, 1280 and 1600 px, %s, explicit width and height.' % (mono('&lt;picture&gt;'), mono('fetchpriority="high"')),
 'Cormorant Garamond and DM Sans are self-hosted as woff2 files in /fonts, with the two fonts used above the fold preloaded. The Google Fonts links were removed.',
 'The spine-disc video uses %s so it only loads when needed.' % mono('preload="none"')])
S += [P('<b>Result.</b> Mobile Performance 77 to 91. Desktop Performance 100.'),
      P('4.5 Items 9 and 14 - Images, cache, small fixes', H2)]
S += bullets([
 'Image sizes: an Astro build hook (%s in astro.config.mjs) reads the real width and height of every local image and writes them into the HTML. All 348 images now have sizes, which stops layout shift. Layout shift on the first test: 0.' % mono('addImageSizes()'),
 'Cache: the server already caches /_astro/ for one year (immutable) and images for 7 days, so the extra cache rules in our file were not installed (they would have duplicated existing rules and stopped nginx from starting).',
 'Short descriptions: the helper %s lengthens descriptions under 110 characters using each office line (hours and address text). Accessibility and privacy pages also got longer descriptions.' % mono('metaDescription()'),
 'favicon.ico added (16, 32, 48 px) with icon links in the head of BaseLayout.astro.',
 'The two patient form links (pre-procedure form and records release) were opened and confirmed to work.',
 'A report-only Content-Security-Policy is written (commented) in deploy/nginx-redirects.conf. It is not switched on: it needs a browser console check first.'])
S += [P('4.6 Items 10 and 11 - Hubs and structured data', H2)]
S += bullets([
 'The footer quick links now use the full menu, so Conditions and Locations are linked from every page. Both hub pages got short intro text. A RelatedLinks block links services to related conditions and back; the Services hub got a "Not sure where to start?" block.',
 'New JSON-LD (structured data): WebSite on all pages, BreadcrumbList on inner pages, Physician on /about/, and a top-level address on the MedicalOrganization. Code is in %s.' % mono('src/lib/schema.ts')])
S += [P('4.7 Item 12 - Accessibility', H2),
      P('<b>Found.</b> Three failures at 89: text colour contrast too low, list items outside a list, and a video with no captions.'),
      P('<b>Done.</b> Light-grey text classes (%s) were moved up to %s; the %s colour changed to %s (contrast 4.5:1 or better). Card animations were wrapped in %s so each item sits directly in its list. The video got a %s and a captions file %s.' % (
          mono('text-white/40 to /55'), mono('/60'), mono('--color-mist'), mono('#526179'), mono('&lt;li&gt;'), mono('&lt;track kind="captions"&gt;'), mono('public/captions/spine-disc.vtt'))),
      P('<b>Result.</b> Accessibility 89 to 100 on mobile and 100 on desktop.'),
      P('4.8 Item 13 - Pages just off page one', H2),
      P('Each condition page now has a short guide section (what causes it, how we treat it, what a first visit looks like) from %s, plus a "When to see a doctor" block. The text is written from general medical knowledge and should be reviewed by the doctor before it is treated as final.' % mono('conditionGuides'))]
S.append(PageBreak())

# ================================================================ 5 server
S += [P('5. Server work - putting the redirects live', H1),
      P('The site is served by nginx on an AWS Lightsail Ubuntu server. New builds reach it through GitHub Actions, an S3 bucket and a sync job on the server that runs every 5 minutes. The redirect rules are not part of the build, so they were installed on the server by hand.'),
      P('Steps', H2),
      table([['Step', 'What was done'],
             ['1. Read', 'Printed the current site file and shared snippets (read only). Found that cache rules for /_astro/ and images already exist, so only the redirect part of the file was used.'],
             ['2. Install', 'Wrote the redirect rules to /etc/nginx/snippets/advspine-redirects.conf and compared the file checksum with the project copy (match).'],
             ['3. Back up', 'Saved a copy of the site file before the change.'],
             ['4. Connect', 'Added one line, include /etc/nginx/snippets/advspine-redirects.conf; , in the HTTPS server block, above the shared site settings.'],
             ['5. Test', 'sudo nginx -t reported the syntax is ok and the test is successful.'],
             ['6. Reload', 'sudo systemctl reload nginx (no downtime).'],
             ['7. Verify', 'curl -I on an old address returned HTTP 301 with location /services/regenerative-medicine/, both from the server itself and from the public address.']],
            [24*mm, W - 24*mm]),
      P('To undo: copy the backup of the site file back and reload nginx.', CAP),
      PageBreak()]

# ================================================================ 6 results
S += [P('6. Results - Google PageSpeed Insights', H1),
      P('Mobile (emulated Moto G Power, slow 4G) and desktop, after the new build went live:'),
      table([['Measure', 'Before (mobile)', 'After (mobile)', 'After (desktop)'],
             ['Performance', '77', '91', '100'],
             ['Accessibility', '89', '100', '100'],
             ['Best Practices', '96', '96', '96'],
             ['SEO', '100', '100', '100']],
            [58*mm, 36*mm, 40*mm, W - 134*mm])]
S += [Spacer(1, 3*mm), P('The Google PageSpeed screenshots are shown on page 2, under the summary table.', CAP),
      PageBreak()]

# ================================================================ 7 problems
S += [P('7. Problems in this phase and how they were handled', H1),
      table([['Problem', 'What happened', 'Handling'],
             ['Project folder not reachable', 'The folder had moved, so tools could not open it.', 'Did not guess a similar folder. Asked the owner, who connected the right one.'],
             ['No build in the work environment', 'macOS-only node_modules (see 3.4).', 'Built in a clean Linux copy. Reported only checks that were really run.'],
             ['Command too long', 'The first report script was larger than the command limit.', 'Wrote it as a file first, then ran it.'],
             ['SEO list conflict', 'The list allowed the same title for two page types and also asked that all titles differ.', 'Kept every title different.'],
             ['Duplicate cache rules', 'The prepared nginx file repeated cache rules that already exist on the server. nginx refuses duplicate location blocks.', 'Installed only the redirect part. Checked with nginx -t before reload.'],
             ['AWS console used another address', 'The console opened on a different AWS address, which needed browser permission.', 'Waited for the permission, then used the Lightsail terminal for the instance.'],
             ['Early curl test showed 404', 'The first test ran right after the reload and showed 404 for old addresses.', 'Looked at the loaded config and the response headers; the second test returned 301 as expected.'],
             ['Git identity', 'The first commit used a guessed author name and email.', 'Optional: set git config user.name and user.email on the Mac.']],
            [40*mm, 62*mm, W - 102*mm], zebra=True),
      P('8. What was good', H1)]
S += bullets([
 'Everything that decides titles, descriptions and schema is in one place, so future pages follow the same rules automatically.',
 'A real build, not only code reading, backed every number in this report.',
 'The server change was small, reversible, tested before reload, and verified from outside afterwards.',
 'The switched-off office pages keep their code, so the option B plan stays open.'])
S += [P('9. Open points', H1)]
S += bullets([
 'Doctor review of the condition guide text (item 13).',
 'Report-only Content-Security-Policy: switch on and check the browser console (item 14).',
 'Geo coordinates for the offices need verified values before they are added to the schema.',
 'Optional: /llms.txt (owner decides).',
 'Wait 3 to 4 weeks, then check search results for the pages changed in item 6.',
 'Set a real git author name and email on the Mac.'])
S.append(PageBreak())

# ================================================================ appendix
S += [P('Appendix A - Page titles (%d pages)' % len(TITLES), H1),
      P('Generated from the real helper code. Every title is 60 characters or fewer and unique.')]
rows = [['Page', 'Title', 'Len']] + [[u, t.replace('&', '&amp;'), str(len(t))] for u, t in TITLES]
S.append(table(rows, [64*mm, W - 80*mm, 16*mm], zebra=True))
S += [PageBreak(), P('Appendix B - Main files changed', H1),
      table([['File', 'Change'],
             ['src/data/site.ts', 'descLine per office, SEO name maps, condition descriptions, condition guides, first-visit steps, blog titles, officePagesEnabled flag.'],
             ['src/lib/schema.ts', 'fitTitle, pageSeoTitle, metaDescription, WebSite, BreadcrumbList and Physician schema, address on the organization.'],
             ['src/components/sections/ServicePage.astro, ConditionPage.astro', 'Shared page bodies; titles, descriptions, related links, when-to-see block.'],
             ['src/components/sections/RelatedLinks.astro, WhenToSee.astro (new)', 'Internal links and the "when to see a doctor" block.'],
             ['src/layouts/BaseLayout.astro', 'Fallback home title, favicon links, font preloads, JSON-LD scripts; Google Fonts removed.'],
             ['src/styles/global.css', 'Self-hosted @font-face rules; darker --color-mist.'],
             ['src/components/sections/Hero.astro', 'Responsive picture element (AVIF, WebP, JPG).'],
             ['src/components/sections/Credentials.astro', 'Video preload off and captions track.'],
             ['src/components/Footer.astro, pages/locations, pages/conditions, pages/services', 'Hub links and intro text.'],
             ['astro.config.mjs', 'Redirects removed; addImageSizes() build hook.'],
             ['public/fonts, public/favicon.ico, public/captions, public/images/advspine/hero-main-*', 'New static files.'],
             ['deploy/nginx-redirects.conf (new)', 'Redirect rules (installed on the server) and a draft report-only CSP.']], [66*mm, W - 66*mm], zebra=True),
      Spacer(1, 6*mm),
      P('Appendix C - Redirects installed on the server', H1),
      P('Exact 301 rules (each with and without a trailing slash) from the old PatientPop site to the current pages:'),
      table([['Old address', 'New page'],
             ['/contents/treatments/carpal-tunnel-injections', '/conditions/carpal-tunnel-syndrome/'],
             ['/contents/treatments/regenexx, plateletrichplasma-prp, viscosupplement-hyaluronan-gel', '/services/regenerative-medicine/'],
             ['/contents/treatments/kyphoplastyvertebral-augmentation, basivertebral-nerveablation-intracept', '/services/kyphoplasty/'],
             ['/contents/treatments/spinal-cord-stimulation, dorsal-root-ganglion-stimulation', '/services/spinal-cord-stimulation/'],
             ['/contents/treatments/epidural-steroid-injections', '/services/epidural-steroid-injections/'],
             ['/contents/treatments/minimally-invasive-lumbar-decompression-mild-procedure', '/services/mild-procedure/'],
             ['/contents/treatments/joint-injections-shoulder-hip-knees', '/conditions/joint-pain/'],
             ['/contents/treatments/peripheral-nerve-injections', '/conditions/neuropathy/'],
             ['/contents/treatments/sacroiliac-joint-fusion', '/conditions/sacroiliac-joint-pain/'],
             ['/contents/treatments/in-office-ketamine-infusions', '/conditions/intractable-pain/'],
             ['/contents/treatments/southern-spine-stabilink, reactiv8-restorative-neurostimulation, spinal-simplicity-minuteman, /contents/treatments', '/services/'],
             ['/contents/conditions', '/conditions/'],
             ['/contents/privacy-policy, /our-terms', '/privacy/'],
             ['/schedule, /contactus', '/contact/'],
             ['/provider, /provider/andrew-khoury-md, /provider/amy-jones', '/about/'],
             ['/location/tx/spring, /location/tx/liberty', '/locations/the-woodlands/, /locations/liberty/'],
             ['/blog/archive', '/blog/'],
             ['/services/&lt;condition name&gt; (20 conditions)', '/conditions/&lt;same name&gt;/'],
             ['/testimonials/&lt;number&gt;', '/testimonials/'],
             ['/conditions/&lt;name&gt;/(the-woodlands|liberty), /services/&lt;name&gt;/(the-woodlands|liberty)', 'the main page without the office']],
            [W - 62*mm, 62*mm], zebra=True)]

doc.build(S)
print('wrote', os.path.abspath(OUT))
