#!/usr/bin/env python3
# Writes templates/<slug>/{template.json,document.json} for every subtype in the catalogue.
# Usage: python3 tools/generate_templates.py   (previews: tools/previews.sh)
import json, os, shutil, sys

sys.path.insert(0, os.path.dirname(__file__))
from catalog import TYPES
from catalog_more import MORE_TYPES

TYPES = {**TYPES, **MORE_TYPES}
ROOT = os.path.join(os.path.dirname(__file__), "..", "templates")

# Curated palettes and type pairings. primary must read well on background, the runtime picks button text colour.
THEMES = {
    "ember":    {"colors": {"primary": "#c8501d", "background": "#faf7f2", "text": "#1b1712", "surface": "#ffffff"}, "fonts": {"heading": "fraunces", "body": "inter"}, "radius": "md"},
    "ocean":    {"colors": {"primary": "#1d5bd8", "background": "#f6f8fc", "text": "#0d1526", "surface": "#ffffff"}, "fonts": {"heading": "manrope", "body": "manrope"}, "radius": "md"},
    "forest":   {"colors": {"primary": "#2f6b4f", "background": "#f5f3ec", "text": "#172119", "surface": "#fffdf8"}, "fonts": {"heading": "fraunces", "body": "dm-sans"}, "radius": "lg"},
    "noir":     {"colors": {"primary": "#d9b47a", "background": "#0f0f10", "text": "#f3efe7", "surface": "#19191b"}, "fonts": {"heading": "playfair", "body": "inter"}, "radius": "sm"},
    "blossom":  {"colors": {"primary": "#b83a63", "background": "#fbf5f3", "text": "#2a1a1f", "surface": "#ffffff"}, "fonts": {"heading": "cormorant", "body": "dm-sans"}, "radius": "lg"},
    "sand":     {"colors": {"primary": "#9a5f33", "background": "#f6f0e6", "text": "#2b2118", "surface": "#fffaf2"}, "fonts": {"heading": "dm-serif", "body": "dm-sans"}, "radius": "md"},
    "slate":    {"colors": {"primary": "#3655d4", "background": "#ffffff", "text": "#0f172a", "surface": "#f6f8fb"}, "fonts": {"heading": "inter", "body": "inter"}, "radius": "md"},
    "citrus":   {"colors": {"primary": "#f2b705", "background": "#fffdf5", "text": "#1d1a10", "surface": "#ffffff"}, "fonts": {"heading": "syne", "body": "dm-sans"}, "radius": "lg"},
    "clinic":   {"colors": {"primary": "#0d7f7a", "background": "#f4f9f9", "text": "#0f2526", "surface": "#ffffff"}, "fonts": {"heading": "plus-jakarta", "body": "plus-jakarta"}, "radius": "lg"},
    "plum":     {"colors": {"primary": "#6a3df0", "background": "#f8f6ff", "text": "#160f2b", "surface": "#ffffff"}, "fonts": {"heading": "outfit", "body": "outfit"}, "radius": "lg"},
    "charcoal": {"colors": {"primary": "#ff5a36", "background": "#111214", "text": "#f5f5f4", "surface": "#1b1c1f"}, "fonts": {"heading": "space-grotesk", "body": "inter"}, "radius": "md"},
    "paper":    {"colors": {"primary": "#111111", "background": "#ffffff", "text": "#111111", "surface": "#f5f5f2"}, "fonts": {"heading": "instrument-serif", "body": "inter"}, "radius": "none"},
    "olive":    {"colors": {"primary": "#58682b", "background": "#f4f2e9", "text": "#23261a", "surface": "#fbfaf4"}, "fonts": {"heading": "fraunces", "body": "manrope"}, "radius": "md"},
    "navy":     {"colors": {"primary": "#14397d", "background": "#f7f6f2", "text": "#101827", "surface": "#ffffff"}, "fonts": {"heading": "dm-serif", "body": "inter"}, "radius": "sm"},
    "rose":     {"colors": {"primary": "#a9655c", "background": "#fbf7f4", "text": "#3a2a27", "surface": "#ffffff"}, "fonts": {"heading": "cormorant", "body": "outfit"}, "radius": "lg"},
    "mint":     {"colors": {"primary": "#11875a", "background": "#f5fbf8", "text": "#0f1f17", "surface": "#ffffff"}, "fonts": {"heading": "manrope", "body": "manrope"}, "radius": "lg"},
    "sunset":   {"colors": {"primary": "#f2542d", "background": "#fff8f3", "text": "#1f140f", "surface": "#ffffff"}, "fonts": {"heading": "syne", "body": "manrope"}, "radius": "lg"},
    "sky":      {"colors": {"primary": "#0b72c4", "background": "#f5fbff", "text": "#0b1b2b", "surface": "#ffffff"}, "fonts": {"heading": "plus-jakarta", "body": "plus-jakarta"}, "radius": "lg"},
}

CONTACT = {"email": "hello@example.com", "phone": "+1 555 0100", "address": "12 Example Street\nYour town"}


def items(section_id, rows, keys):
    return [{"id": f"{section_id}-{i + 1}", **{k: v for k, v in zip(keys, row) if v not in (None, "")}} for i, row in enumerate(rows)]


def link(label, href):
    return {"label": label, "href": href}


def section(sid, kind, variant, props, rows=None, tone="default"):
    s = {"id": sid, "type": kind, "variant": variant, "props": {**{k: v for k, v in props.items() if v not in (None, "", [])}, "tone": tone}}
    if rows is not None:
        s["items"] = rows
    return s


def contact_section(s, variant="simple", tone="default", hours=None, heading="Get in touch"):
    return section("s-contact", "contact", variant, {"eyebrow": "Contact", "heading": heading, "text": "We would love to hear from you.", **CONTACT, "hours": hours}, tone=tone)


def faq(rows, variant="split", tone="alt"):
    return section("s-faq", "faq", variant, {"eyebrow": "FAQ", "heading": "Questions, answered"}, items("s-faq", rows, ["question", "answer"]), tone)


def services_layout(t, s):
    secs = [
        section("s-hero", "hero", "split", {"eyebrow": s["eyebrow"], "heading": s["heading"], "text": s["text"], "primary": link(s["cta"], "#s-contact"), "secondary": link("Our services", "#s-services")}),
        section("s-services", "features", "grid", {"eyebrow": "Services", "heading": "What we do"}, items("s-services", s["services"], ["title", "text"]), "alt"),
        section("s-about", "text", "image", {"eyebrow": "About", "heading": s["about"][0], "body": s["about"][1]}),
    ]
    nav = [link("Services", "#s-services"), link("About", "#s-about")]
    if s.get("prices"):
        secs.append(section("s-prices", "pricelist", "rows", {"eyebrow": "Prices", "heading": "Simple, clear pricing", "note": "Prices are a guide. Ask us for a quote."}, items("s-prices", [(n, d, p) for n, d, p in s["prices"]], ["name", "description", "price"]), "alt"))
        nav.append(link("Prices", "#s-prices"))
    if t.get("steps"):
        secs.append(section("s-process", "steps", "row", {"eyebrow": "How it works", "heading": "Getting started is easy"}, items("s-process", t["steps"], ["title", "text"]), "default" if s.get("prices") else "alt"))
    if t.get("faq"):
        secs.append(faq(t["faq"], tone="alt" if not s.get("prices") else "default"))
    secs.append(section("s-cta", "cta", "band", {"heading": "Ready when you are", "text": "Tell us what you need and we will get back to you quickly.", "link": link(s["cta"], "#s-contact")}, tone="inverse"))
    secs.append(contact_section(s))
    nav.append(link("Contact", "#s-contact"))
    return secs, nav


def food_layout(t, s):
    rows = []
    for category, dishes in s["menu"]:
        rows += [(n, d, p, category, tag) for n, d, p, tag in dishes]
    hours = "\n".join(f"{d}: {h}" for d, h in t["hours"])
    secs = [
        section("s-hero", "hero", "cover", {"eyebrow": s["eyebrow"], "heading": s["heading"], "text": s["text"], "primary": link(s["cta"], "#s-contact"), "secondary": link("View the menu", "#s-menu"), "note": "Open every day"}),
        section("s-about", "text", "image-left", {"eyebrow": "About", "heading": s["about"][0], "body": s["about"][1]}),
        section("s-menu", "pricelist", "menu", {"eyebrow": "Menu", "heading": "On the menu", "note": "Please tell us about any allergies when you order."}, items("s-menu", rows, ["name", "description", "price", "category", "tag"]), "alt"),
        section("s-gallery", "gallery", "mosaic", {"eyebrow": "Gallery", "heading": "A look inside"}, []),
        section("s-hours", "hours", "card", {"eyebrow": "Visit", "heading": "Opening hours", "text": "Walk-ins welcome. Book ahead for groups and weekends.", "note": "Hours may change on public holidays."}, items("s-hours", t["hours"], ["days", "time"]), "inverse"),
        faq(t["faq"], "centered", "default"),
        contact_section(s, "split", "alt", hours, "Find us"),
    ]
    return secs, [link("Menu", "#s-menu"), link("About", "#s-about"), link("Hours", "#s-hours"), link("Contact", "#s-contact")]


def creative_layout(t, s):
    secs = [
        section("s-hero", "hero", "minimal", {"eyebrow": s["eyebrow"], "heading": s["heading"], "text": s["text"], "primary": link(s["cta"], "#s-contact"), "secondary": link("See the work", "#s-work")}),
        section("s-work", "gallery", "mosaic", {"eyebrow": "Work", "heading": "Selected work"}, []),
        section("s-services", "features", "numbered", {"eyebrow": "Services", "heading": "How I can help"}, items("s-services", s["services"], ["title", "text"]), "alt"),
        section("s-about", "text", "image", {"eyebrow": "About", "heading": s["about"][0], "body": s["about"][1]}),
    ]
    if t.get("faq"):
        secs.append(faq(t["faq"]))
    secs.append(section("s-cta", "cta", "split", {"heading": "Have a project in mind?", "text": "Tell me about it and I will reply within a couple of days.", "link": link(s["cta"], "#s-contact")}, tone="primary"))
    secs.append(contact_section(s))
    return secs, [link("Work", "#s-work"), link("Services", "#s-services"), link("About", "#s-about"), link("Contact", "#s-contact")]


def resume_layout(t, s):
    secs = [
        section("s-hero", "hero", "minimal", {"eyebrow": s["eyebrow"], "heading": s["heading"], "text": s["text"], "primary": link(s["cta"], "#s-contact"), "secondary": link("Experience", "#s-experience")}),
        section("s-about", "text", "left", {"eyebrow": "About", "heading": s["about"][0], "body": s["about"][1]}),
        section("s-experience", "timeline", "list", {"eyebrow": "Experience", "heading": "Where I have worked"}, items("s-experience", s["timeline"], ["period", "title", "org", "text"]), "alt"),
        section("s-skills", "features", "split", {"eyebrow": "Skills", "heading": "What I do best"}, items("s-skills", s["services"], ["title", "text"])),
        section("s-cta", "cta", "band", {"heading": "Let's work together", "text": "I am open to new roles and freelance projects.", "link": link(s["cta"], "#s-contact")}, tone="inverse"),
        section("s-contact", "contact", "simple", {"eyebrow": "Contact", "heading": "Say hello", "email": CONTACT["email"]}),
    ]
    return secs, [link("About", "#s-about"), link("Experience", "#s-experience"), link("Contact", "#s-contact")]


def links_layout(t, s):
    rows = [{"id": f"s-links-{i + 1}", "link": link(label, href), **({"text": sub} if sub else {})} for i, (label, href, sub) in enumerate(s["links"])]
    return [section("s-links", "links", "stack", {"heading": s["heading"], "text": s["text"]}, rows)], []


def events_layout(t, s):
    secs = [
        section("s-hero", "hero", "centered", {"eyebrow": s["eyebrow"], "heading": s["heading"], "text": s["text"], "primary": link(s["cta"], "#s-rsvp"), "secondary": link("Schedule", "#s-schedule"), "note": f"{s['date']}  ·  {s['location']}"}),
        section("s-story", "text", "center", {"eyebrow": "About", "heading": s["about"][0], "body": s["about"][1]}),
        section("s-schedule", "schedule", "list", {"eyebrow": "Schedule", "heading": "The day", "date": s["date"], "location": s["location"]}, items("s-schedule", s["schedule"], ["time", "title", "text", "speaker"]), "alt"),
        faq(s["faq"], "centered", "default"),
        section("s-rsvp", "cta", "band", {"heading": "Will you join us?", "text": "Let us know if you can make it.", "link": link(s["cta"], "mailto:hello@example.com")}, tone="primary"),
    ]
    return secs, [link("About", "#s-story"), link("Schedule", "#s-schedule"), link("Questions", "#s-faq")]


def community_layout(t, s):
    secs = [
        section("s-hero", "hero", "split", {"eyebrow": s["eyebrow"], "heading": s["heading"], "text": s["text"], "primary": link(s["cta"], "#s-cta"), "secondary": link("What we do", "#s-work")}),
        section("s-work", "features", "grid", {"eyebrow": "What we do", "heading": "How we help"}, items("s-work", s["services"], ["title", "text"]), "alt"),
        section("s-about", "text", "image", {"eyebrow": "About", "heading": s["about"][0], "body": s["about"][1]}),
        section("s-involved", "steps", "row", {"eyebrow": "Get involved", "heading": "Ways to help"}, items("s-involved", [("Volunteer", "Give a few hours and make a real difference."), ("Donate", "Every gift, large or small, keeps our work going."), ("Spread the word", "Tell friends and follow along.")], ["title", "text"]), "alt"),
        section("s-cta", "cta", "band", {"heading": "Be part of it", "text": "Join us and help make a difference.", "link": link(s["cta"], "#s-contact")}, tone="primary"),
        contact_section(s),
    ]
    return secs, [link("What we do", "#s-work"), link("About", "#s-about"), link("Get involved", "#s-involved"), link("Contact", "#s-contact")]


def stays_layout(t, s):
    secs = [
        section("s-hero", "hero", "cover", {"eyebrow": s["eyebrow"], "heading": s["heading"], "text": s["text"], "primary": link(s["cta"], "#s-contact"), "secondary": link("Learn more", "#s-about")}),
        section("s-about", "text", "image", {"eyebrow": "Welcome", "heading": s["about"][0], "body": s["about"][1]}),
        section("s-features", "features", "grid", {"eyebrow": "Highlights", "heading": "What to expect"}, items("s-features", s["services"], ["title", "text"]), "alt"),
    ]
    nav = [link("About", "#s-about")]
    if s.get("rooms"):
        title = "Tours" if s["label"] == "Tour operator" else "Rooms"
        secs.append(section("s-rooms", "pricelist", "cards", {"eyebrow": title, "heading": f"{title} and rates", "note": "Rates vary by season. Contact us for exact prices."}, items("s-rooms", s["rooms"], ["name", "description", "price"])))
        nav.append(link(title, "#s-rooms"))
    secs.append(section("s-gallery", "gallery", "wide", {"eyebrow": "Gallery", "heading": "Take a look"}, [], "alt" if s.get("rooms") else "default"))
    secs.append(faq(t["faq"], tone="default" if s.get("rooms") else "alt"))
    secs.append(section("s-cta", "cta", "band", {"heading": "Ready to plan your stay?", "text": "Get in touch and we will help with everything.", "link": link(s["cta"], "#s-contact")}, tone="inverse"))
    secs.append(contact_section(s, "split"))
    nav += [link("Gallery", "#s-gallery"), link("Contact", "#s-contact")]
    return secs, nav


def tech_layout(t, s):
    secs = [
        section("s-hero", "hero", "centered", {"eyebrow": s["eyebrow"], "heading": s["heading"], "text": s["text"], "primary": link(s["cta"], "#s-cta"), "secondary": link("See features", "#s-features")}),
        section("s-features", "features", "grid", {"eyebrow": "Features", "heading": "Everything you need, nothing you do not"}, items("s-features", s["services"], ["title", "text"]), "alt"),
        section("s-how", "steps", "row", {"eyebrow": "How it works", "heading": "Up and running in minutes"}, items("s-how", t["steps"], ["title", "text"])),
    ]
    nav = [link("Features", "#s-features"), link("How it works", "#s-how")]
    if s.get("plans"):
        secs.append(section("s-pricing", "pricelist", "cards", {"eyebrow": "Pricing", "heading": "Simple pricing", "text": "Start free and upgrade when you are ready."}, items("s-pricing", s["plans"], ["name", "description", "price"]), "alt"))
        nav.append(link("Pricing", "#s-pricing"))
    secs.append(faq(t["faq"], "centered", "default" if s.get("plans") else "alt"))
    secs.append(section("s-cta", "cta", "band", {"heading": "Ready to get started?", "text": "It only takes a minute.", "link": link(s["cta"], "mailto:hello@example.com")}, tone="primary"))
    nav.append(link("FAQ", "#s-faq"))
    return secs, nav


def retail_layout(t, s):
    hours = "\n".join(f"{d}: {h}" for d, h in t["hours"])
    secs = [
        section("s-hero", "hero", "split", {"eyebrow": s["eyebrow"], "heading": s["heading"], "text": s["text"], "primary": link(s["cta"], "#s-contact"), "secondary": link("Our story", "#s-about")}),
        section("s-collections", "features", "grid", {"eyebrow": "In store", "heading": "What you will find"}, items("s-collections", s["services"], ["title", "text"]), "alt"),
        section("s-about", "text", "image-left", {"eyebrow": "About", "heading": s["about"][0], "body": s["about"][1]}),
        section("s-hours", "hours", "card", {"eyebrow": "Visit", "heading": "Opening hours", "text": "Come and say hello."}, items("s-hours", t["hours"], ["days", "time"]), "inverse"),
        contact_section(s, "split", "default", hours, "Find us"),
    ]
    return secs, [link("In store", "#s-collections"), link("About", "#s-about"), link("Visit", "#s-hours")]


LAYOUTS = {"services": services_layout, "food": food_layout, "creative": creative_layout, "resume": resume_layout, "links": links_layout,
           "events": events_layout, "community": community_layout, "stays": stays_layout, "tech": tech_layout, "retail": retail_layout}


# Page and subtle backgrounds alternate down the page, dark and brand-colour bands stay where the layout put them.
def alternate(sections):
    shade = "alt"
    for s in sections[1:]:
        if s["props"].get("tone") in ("inverse", "primary"):
            shade = "alt"
            continue
        s["props"]["tone"] = shade
        shade = "default" if shade == "alt" else "alt"
    return sections


def document(name, theme, sections, nav, cta=None):
    sections = alternate(sections)
    doc = {"schema": 1, "site": {"name": name, "lang": "en"}, "theme": THEMES[theme], "nav": {"links": nav}, "pages": [{"id": "p-home", "slug": "/", "title": "Home", "seo": {"description": ""}, "sections": sections}], "footer": {"text": "", "social": []}}
    if cta:
        doc["nav"]["cta"] = cta
    return doc


def write(slug, meta, doc):
    folder = os.path.join(ROOT, slug)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "template.json"), "w") as f:
        json.dump({**meta, "preview": "preview.jpg"}, f, indent=4, ensure_ascii=False)
        f.write("\n")
    with open(os.path.join(folder, "document.json"), "w") as f:
        json.dump(doc, f, indent=4, ensure_ascii=False)
        f.write("\n")


def generic():
    base = {"eyebrow": "Welcome", "cta": "Get in touch",
            "services": [("First highlight", "Describe something people love about you."), ("Second highlight", "Another reason to choose you."), ("Third highlight", "Keep each one short and specific.")],
            "about": ("About us", "Tell your story here. Who you are, how you started and what you care about.\n\nA second paragraph can cover what makes you different.")}
    yield "starter", {"name": "Starter", "description": "A clean, friendly one-page site that works for anything.", "generic": True, "sort": 100}, \
        "ember", services_layout({"steps": TYPES["business"]["steps"], "faq": TYPES["business"]["faq"]}, {**base, "heading": "Welcome to your new website", "text": "Say in one or two sentences what you do and who it is for."})
    yield "bold", {"name": "Bold", "description": "Dark, confident and modern, with big type.", "generic": True, "sort": 101}, \
        "charcoal", creative_layout({}, {**base, "eyebrow": "Hello", "heading": "Something big starts here", "text": "Use this space to say what you do in a single, confident line.", "cta": "Get in touch", "services": base["services"]})
    yield "minimal", {"name": "Minimal", "description": "Quiet, editorial and text-led. Lets your words do the work.", "generic": True, "sort": 102}, \
        "paper", creative_layout({}, {**base, "eyebrow": "Introduction", "heading": "A simple page, beautifully set", "text": "Write a short introduction here.", "cta": "Contact", "services": base["services"]})


def main():
    slugs = []
    for type_key, t in TYPES.items():
        for i, (sub_key, s) in enumerate(t["subtypes"].items()):
            layout = LAYOUTS[s.get("layout", t["layout"])]
            sections, nav = layout(t, s)
            cta = link(s["cta"], "#s-contact") if any(x["id"] == "s-contact" for x in sections) and s.get("cta") else None
            slug = f"{type_key}-{sub_key}"
            meta = {"name": s["label"], "description": s["text"], "type": type_key, "type_label": t["label"], "subtype": sub_key, "subtype_label": s["label"], "sort": list(TYPES).index(type_key) * 10 + i}
            write(slug, meta, document(s["label"], s["theme"], sections, nav, cta))
            slugs.append(slug)
    for slug, meta, theme, (sections, nav) in generic():
        write(slug, meta, document("Your website", theme, sections, nav, link("Get in touch", "#s-contact")))
        slugs.append(slug)
    for folder in os.listdir(ROOT):
        if folder not in slugs and os.path.isdir(os.path.join(ROOT, folder)):
            shutil.rmtree(os.path.join(ROOT, folder))
    print(f"{len(slugs)} templates written")


if __name__ == "__main__":
    main()
