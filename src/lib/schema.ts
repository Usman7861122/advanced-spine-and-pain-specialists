/**
 * schema.org structured data (JSON-LD) for treatment and condition pages.
 * Tells search engines what the page is about and which local clinic offers it,
 * with the address of every office. Helps "near me" and "in The Woodlands, TX" searches.
 */
import { site, services, conditions, locations, posts, team } from '@data/site';

interface Loc {
  name: string;
  line1: string;
  line2: string;
  hoursSummary: string;
}

const clinic = (l: Loc) => ({
  '@type': 'MedicalClinic',
  name: `${site.name} – ${l.name}, TX`,
  telephone: site.phone,
  email: site.email,
  medicalSpecialty: 'PainMedicine',
  address: {
    '@type': 'PostalAddress',
    streetAddress: l.line1,
    addressLocality: l.name,
    addressRegion: 'TX',
    postalCode: l.line2.match(/\d{5}/)?.[0],
    addressCountry: 'US',
  },
});

export function medicalPageSchema(opts: {
  name: string;
  description: string;
  url: string;
  kind: 'MedicalProcedure' | 'MedicalCondition';
  locations: Loc[];
}) {
  return {
    '@context': 'https://schema.org',
    '@type': 'MedicalWebPage',
    name: opts.name,
    description: opts.description,
    url: opts.url,
    about: { '@type': opts.kind, name: opts.name },
    provider: opts.locations.map(clinic),
    areaServed: opts.locations.map((l) => ({ '@type': 'City', name: `${l.name}, TX` })),
  };
}

/**
 * Site-wide structured data for the practice (added to every page by BaseLayout).
 * One organization with both offices, their hours, and Dr. Khoury.
 */
export function organizationSchema(opts: {
  siteUrl: string;
  locations: (Loc & { slug: string; hours: { day: string; hours: string }[] })[];
}) {
  const base = opts.siteUrl.replace(/\/$/, '');
  return {
    '@context': 'https://schema.org',
    '@type': 'MedicalOrganization',
    '@id': `${base}/#organization`,
    name: site.name,
    url: `${base}/`,
    logo: `${base}/images/logo.png`,
    image: `${base}/images/og-image.jpg`,
    description: site.description,
    telephone: site.phone,
    email: site.email,
    medicalSpecialty: 'PainMedicine',
    address: clinic(opts.locations[0]).address,
    sameAs: Object.values(site.social).filter(Boolean),
    founder: {
      '@type': 'Physician',
      name: 'Andrew M. Khoury, MD',
      url: `${base}/about/#khoury`,
      medicalSpecialty: ['Anesthesia', 'PainMedicine'],
    },
    department: opts.locations.map((l) => ({
      ...clinic(l),
      '@id': `${base}/locations/${l.slug}/#clinic`,
      url: `${base}/locations/${l.slug}/`,
      image: `${base}/images/og-image.jpg`,
      openingHoursSpecification: l.hours
        .filter((h) => h.hours !== 'Closed')
        .map((h) => ({ '@type': 'OpeningHoursSpecification', dayOfWeek: h.day, opens: '08:00', closes: '17:00' })),
    })),
  };
}

/** "Back pain" → "Back Pain", "CRPS type 1 (reflex ...)" → "CRPS Type 1" (for page titles). */
export const titleCase = (t: string) =>
  t
    .replace(/\s*\(.*\)\s*/, ' ')
    .trim()
    .split(' ')
    .map((w) => (w === w.toUpperCase() ? w : w[0].toUpperCase() + w.slice(1)))
    .join(' ');

/**
 * Page title with the brand added only if it fits in 60 characters (Google cuts longer titles).
 * Tries "| Advanced Spine & Pain", then "| Advanced Spine", then no brand.
 */
export function fitTitle(base: string, max = 60) {
  for (const brand of [' | Advanced Spine & Pain', ' | Advanced Spine', '']) {
    if ((base + brand).length <= max) return base + brand;
  }
  return base;
}

/**
 * Title for a treatment or condition page.
 * All offices or Liberty: "<name> in The Woodlands, TX" / "<name> in Liberty, TX".
 * The Woodlands office page: "<name>, The Woodlands Office" (kept different from the main page title).
 */
export function pageSeoTitle(name: string, location?: { slug: string; name: string }, mainName?: string) {
  if (!location) return fitTitle(`${mainName ?? name} in The Woodlands, TX`);
  if (location.slug === 'the-woodlands') return fitTitle(`${name}, The Woodlands Office`);
  return fitTitle(`${name} in ${location.name}, TX`);
}

/**
 * Google shows about 155 characters: first sentence + where + phone, shortened if needed.
 * On a single-office page, pass that office's `officeLine` ("at our Liberty, TX office on Tuesdays, 8 AM to 5 PM")
 * and a description under 110 characters is lengthened with it.
 */
export function metaDescription(text: string, places: string, phone: string, officeLine?: string) {
  const first = text.match(/^.*?[.!?](\s|$)/)?.[0].trim() ?? text;
  const options = [
    `${first} Treated by Dr. Khoury in ${places}. Call ${phone}.`,
    `${first} Dr. Khoury, ${places}. Call ${phone}.`,
    `${first} Dr. Khoury, ${places}.`,
  ];
  const base = options.find((o) => o.length <= 160) ?? first;
  if (officeLine && base.length < 110) {
    const long = `${first} Treated by Dr. Khoury ${officeLine}. Call ${phone}.`;
    if (long.length <= 160) return long;
  }
  return base;
}


/** WebSite data: the name of the site and its address (added to every page by BaseLayout). */
export function websiteSchema(siteUrl: string) {
  const base = siteUrl.replace(/\/$/, '');
  return {
    '@context': 'https://schema.org',
    '@type': 'WebSite',
    '@id': `${base}/#website`,
    name: site.name,
    alternateName: site.shortName,
    url: `${base}/`,
    inLanguage: 'en-US',
    publisher: { '@id': `${base}/#organization` },
  };
}

const sectionNames: Record<string, string> = {
  services: 'Treatments',
  conditions: 'Conditions',
  locations: 'Locations',
  blog: 'Blog',
  about: 'About',
  contact: 'Contact',
  testimonials: 'Testimonials',
  privacy: 'Privacy policy',
  accessibility: 'Accessibility',
};

/** Name of the page behind a path segment, for breadcrumbs ("sciatica" under /conditions/ is "Sciatica"). */
function segmentName(section: string, slug: string): string | undefined {
  const clean = (t: string) => t.replace(/\s*\(.*\)\s*/, ' ').replace('®', '').trim();
  if (section === 'services') return clean(services.find((x) => x.slug === slug)?.title ?? '') || undefined;
  if (section === 'conditions') return clean(conditions.find((x) => x.slug === slug)?.title ?? '') || undefined;
  if (section === 'locations') {
    const l = locations.find((x) => x.slug === slug);
    return l ? `${l.name}, TX` : undefined;
  }
  if (section === 'blog') return posts.find((x) => x.slug === slug)?.title;
  return undefined;
}

/** BreadcrumbList for inner pages: Home > Treatments > Kyphoplasty. Returns undefined for the home page and unknown paths. */
export function breadcrumbSchema(pathname: string, siteUrl: string) {
  const base = siteUrl.replace(/\/$/, '');
  const parts = pathname.split('/').filter(Boolean);
  if (parts.length === 0) return undefined;
  const items: { name: string; path: string }[] = [{ name: 'Home', path: '/' }];
  const section = parts[0];
  if (!sectionNames[section]) return undefined;
  items.push({ name: sectionNames[section], path: `/${section}/` });
  if (parts[1]) {
    const name = segmentName(section, parts[1]);
    if (!name) return undefined;
    items.push({ name, path: `/${section}/${parts[1]}/` });
  }
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((it, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: it.name,
      item: `${base}${it.path}`,
    })),
  };
}

/** Dr. Khoury's profile for the About page. Only facts that are shown on that page. */
export function physicianSchema(siteUrl: string) {
  const base = siteUrl.replace(/\/$/, '');
  const dr = team.find((t) => t.slug === 'khoury')!;
  return {
    '@context': 'https://schema.org',
    '@type': 'Physician',
    '@id': `${base}/about/#khoury`,
    name: dr.name,
    url: `${base}/about/#khoury`,
    image: new URL(dr.photo, `${base}/`).href,
    description: dr.bio.match(/^.*?[.!?](\s|$)/)?.[0].trim() ?? dr.bio,
    medicalSpecialty: ['Anesthesia', 'PainMedicine'],
    alumniOf: ['University of Houston', 'University of Texas Medical School at Houston'],
    worksFor: { '@id': `${base}/#organization` },
    affiliation: { '@id': `${base}/#organization` },
  };
}
