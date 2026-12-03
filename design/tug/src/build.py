#!/usr/bin/env python3
"""Assemble the Go Rhino pages from shared partials.

Usage:  python3 src/build.py      (writes the .html pages into the project root)
Asset URLs live in src/assets.json – swap a value there and rebuild to repoint every page.
"""
import json, re, pathlib

SRC = pathlib.Path(__file__).parent
OUT = SRC.parent
A = json.loads((SRC / "assets.json").read_text())
read = lambda n: (SRC / n).read_text()

NAV = [("Rewards", "index.html"), ("Dining", "dining.html"), ("Coffee", "coffee.html"),
       ("Experiences", "experiences.html"), ("My Account", "login.html")]


def nav(active):
    d, m = [], []
    for label, href in NAV:
        if label == active:
            d.append(f'<a href="{href}" aria-current="page" class="border-b-2 border-coral pb-1.5 font-grotesk text-base/6 tracking-[-0.4px] text-coral">{label}</a>')
            m.append(f'<li><a href="{href}" class="text-coral">{label}</a></li>')
        else:
            d.append(f'<a href="{href}" class="font-grotesk text-base/6 tracking-[-0.4px] text-ink hover:text-coral">{label}</a>')
            m.append(f'<li><a href="{href}">{label}</a></li>')
    desk = '<nav class="hidden items-center gap-8 lg:flex" aria-label="Primary">\n        ' + "\n        ".join(d) + "\n      </nav>"
    mob = '<ul class="flex flex-col gap-4 font-grotesk text-base/6 tracking-[-0.4px]">\n        ' + "\n        ".join(m) + "\n      </ul>"
    return desk, mob


def page(title, active, main):
    desk, mob = nav(active)
    html = (read("head.html") + '<body class="bg-canvas font-gilroy text-ink antialiased">\n\n'
            + read("header.html").replace("{{nav_desktop}}", desk).replace("{{nav_mobile}}", mob) + "\n\n"
            + main + "\n\n" + read("footer.html") + "\n\n" + read("script.html") + "</body>\n</html>\n")
    html = html.replace("{{title}}", title)
    html = re.sub(r"\{\{a:([\w-]+)\}\}", lambda m: A[m.group(1)], html)
    assert "{{" not in html, re.findall(r"\{\{[^}]+\}\}", html)
    return html


# ---------------------------------------------------------------- components
def cta(label, href="#", radius="rounded-[10px]", width="w-full lg:w-[292px]", button=False):
    """Coral button with the black arrow block (Figma: 292 x 50.631)."""
    tag, attr = ("button", 'type="submit"') if button else ("a", f'href="{href}"')
    r_right = radius.replace("rounded-", "rounded-r-")
    return (f'<{tag} {attr} class="flex h-[50.631px] {width} overflow-hidden {radius} bg-coral text-left">'
            f'<span class="flex flex-1 items-center pl-[19.64px] text-base leading-none font-bold text-white uppercase">{label}</span>'
            f'<span class="flex w-[52.743px] shrink-0 items-center justify-center {r_right} bg-black">'
            f'<img src="{{{{a:icon-cta-arrow}}}}" alt="" width="12" height="9" class="h-[9.103px] w-[11.854px]" /></span></{tag}>')


def field(label, placeholder, name, typ="text", radius="rounded-[10px]", last=False, select=None):
    pad = " pb-2.5" if last else ""
    base = f"w-full {radius} bg-divider px-4 pt-3 pb-[13px] text-sm leading-[normal] text-ink placeholder:text-[#6b7280] outline-none focus:ring-2 focus:ring-coral/40"
    if select:
        opts = "".join(f"<option>{o}</option>" for o in select)
        ctrl = f'<select id="{name}" name="{name}" class="{base} appearance-none text-[#6b7280]"><option value="">{placeholder}</option>{opts}</select>'
    else:
        ctrl = f'<input id="{name}" name="{name}" type="{typ}" placeholder="{placeholder}" class="{base}" />'
    return (f'<div class="flex flex-col gap-1{pad}"><label for="{name}" class="text-[10px]/[15px] text-ink/40 uppercase">{label}</label>{ctrl}</div>')


def card_shell(inner, extra=""):
    return (f'<div class="rounded-[10px] border border-[rgba(229,189,185,0.15)] bg-white shadow-[0_32px_64px_-12px_rgba(26,28,28,0.08)] {extra}">{inner}</div>')


def offer_head(title, title_cls, sub):
    return (f'<div class="flex flex-col gap-2"><h3 class="{title_cls} font-bold text-coral">{title}</h3>'
            f'<p class="pb-1 text-sm/5 text-ink/40">{sub}</p><div class="h-px bg-muted"></div></div>')


TERMS = '<p class="text-[10px]/[15px] tracking-[-0.5px] text-ink/40 uppercase">By clicking, you agree to our restaurant partner terms &amp; conditions.</p>'


def voucher_sidebar(title, title_cls, sub):
    form = (f'<form class="flex h-[373.631px] flex-col justify-between" action="#" method="post">'
            f'<h4 class="text-2xl/8 font-semibold">Get your voucher instantly</h4>'
            f'<div class="flex flex-col gap-4">'
            + field("Full Name", "e.g. Julian Venter", "name")
            + field("Email Address", "julian@example.com", "email", "email")
            + field("Cell Phone Number", "+27 00 000 0000", "phone", "tel", last=True)
            + cta("request voucher", button=True) + "</div>" + TERMS + "</form>")
    return card_shell(f'<div class="flex flex-col gap-5">{offer_head(title, title_cls, sub)}{form}</div>',
                      "px-[11px] py-[21px] lg:p-[41px]")


def booking_sidebar(partner):
    form = (f'<form class="flex flex-col gap-2.5" action="booking-confirmation.html" method="get">'
            f'<h4 class="text-2xl/8 font-semibold">Book your experience &amp; voucher</h4>'
            + field("Full Name", "e.g. Julian Venter", "name")
            + field("Email Address", "julian@example.com", "email", "email")
            + field("Cell Phone Number", "+27 00 000 0000", "phone", "tel", last=True)
            + field("Branch", "Select a branch", "branch", last=True, select=["Johannesburg", "Pretoria", "Cape Town", "Durban"])
            + field("Booking date and time", "Select date and time", "when", "datetime-local", last=True)
            + field("Number of guests", "2", "guests", "number", last=True)
            + cta("Make a booking", button=True) + TERMS + "</form>")
    return card_shell(f'<div class="flex flex-col gap-5">{offer_head("Make a booking", "text-[40px]/[56px] lg:text-[50px]/[60px]", f"Request your booking &amp; voucher code for {partner} now!")}{form}</div>',
                      "px-[11px] py-[21px] lg:p-[41px]")


def logo_tile(logo, logo_cls, size="size-32", inner="size-24"):
    return (f'<div class="flex {size} shrink-0 items-center justify-center rounded-[20px] bg-white p-4">'
            f'<div class="relative {inner} overflow-hidden"><img src="{{{{a:{logo}}}}}" alt="" class="{logo_cls} grayscale" /></div></div>')


def partner_hero(img_d, img_m, logo, logo_cls, name, tagline, h_desk="lg:h-[500px]", pb="lg:pb-10",
                 name_m="text-[56px]/[64px]", align="lg:items-center", tag_w="lg:w-[722px]"):
    """Partner hero – desktop crop + optional mobile crop, black bottom gradient."""
    pic = (f'<picture><source media="(min-width: 1024px)" srcset="{{{{a:{img_d}}}}}" />'
           f'<img src="{{{{a:{img_m or img_d}}}}}" alt="" class="absolute inset-0 size-full object-cover" /></picture>')
    return f'''<section class="relative flex h-[670px] flex-col justify-end overflow-hidden {h_desk}">
      {pic}
      <div class="absolute inset-x-0 top-0 h-[603px] bg-linear-to-t from-black/80 via-black/20 via-50% to-black/0 lg:h-[651.39px]"></div>
      <div class="relative mx-auto w-full max-w-[1280px] px-5 py-5 lg:px-8 lg:pt-32 {pb}">
        <div class="flex flex-col items-start gap-8 lg:flex-row {align}">
          {logo_tile(logo, logo_cls)}
          <div class="flex flex-col gap-2.5">
            <h1 class="{name_m} font-bold break-words text-white uppercase lg:text-[96px]/[96px]">{name}</h1>
            <p class="font-manrope text-2xl/8 text-white/80 {tag_w}">{tagline}</p>
          </div>
        </div>
      </div>
    </section>'''


BACK = '<a href="{href}" class="text-base/[0.8] font-bold text-coral">← Return to partners</a>'
P = "text-base/[26px] text-ink/70"
PS = "text-base/[26px] font-semibold text-ink/70"


def description(name, blocks, back="index.html"):
    body = "".join(f'<div class="{PS if kind == "s" else P}">{html}</div>' for kind, html in blocks)
    return (f'<div class="flex flex-col gap-6">{BACK.format(href=back)}'
            f'<h2 class="text-5xl/[48px] font-bold">{name}</h2>'
            f'<div class="flex max-w-[672px] flex-col gap-6">{body}</div></div>')


CALL = [("s", "If you prefer to Call or WhatsApp")]
CALL_LINE = ("p", '<p>Call <a href="tel:0101437557" class="underline-offset-2 hover:underline">010 143 7557</a>, or WhatsApp <a href="https://wa.me/27717383238" class="underline-offset-2 hover:underline">071 738 3238</a> (08:00am – 6:00pm, Monday to Friday), or complete the booking form</p>')


def content_grid(sidebar, desc, sidebar_first=True):
    """Desktop: 1216 wide, sidebar 469.333 + description 682.667, 64 gap. Mobile: sidebar then description."""
    s = f'<div class="w-full lg:w-[469.333px] lg:shrink-0">{sidebar}</div>'
    d = f'<div class="w-full px-2.5 lg:w-[682.667px] lg:px-0 {"" if sidebar_first else "lg:order-first"}">{desc}</div>'
    return (f'<section class="mx-auto flex max-w-[1216px] flex-col gap-10 px-2.5 pt-2 pb-10 lg:flex-row lg:items-start lg:gap-16 lg:px-0 lg:pt-[60px] lg:pb-10 lg:mb-10 lg:min-h-[720px]">'
            f'{s}{d}</section>')


# ---------------------------------------------------------------- pages
def stats():
    items = [("stat-customers", "Over R1 billion in claims paid", "h-[121px] lg:h-[142.229px]", "aspect-[267.77/142.229]"),
             ("stat-claims", "Over 30 years in business", "h-[116px] lg:h-[136.238px]", "aspect-[250.429/136.238]"),
             ("stat-offices", "Over 32 offices nationwide", "h-[116px] lg:h-[136.238px]", "aspect-[285.767/136.238]")]
    imgs = "".join(f'<li><img src="{{{{a:{k}}}}}" alt="{alt}" class="{h} {asp}" /></li>' for k, alt, h, asp in items)
    return (f'<section class="bg-canvas py-[50px] lg:pt-[61px] lg:pb-[66px]">'
            f'<ul class="mx-auto flex w-fit flex-col items-start gap-[50px] lg:flex-row lg:gap-[100px]">{imgs}</ul></section>')


def login_hero(left_desktop, mobile_top, card):
    return f'''<section class="relative overflow-hidden bg-canvas lg:h-[500px]">
      <picture><source media="(min-width: 1024px)" srcset="{{{{a:login-hero-desktop}}}}" />
        <img src="{{{{a:login-hero-mobile}}}}" alt="Smiling man enjoying time with friends" class="absolute inset-0 size-full object-cover" /></picture>
      <div class="relative mx-auto flex min-h-[670px] max-w-[1440px] flex-col items-center gap-0 px-5 pt-[92px] pb-[33px] lg:grid lg:h-[500px] lg:min-h-0 lg:grid-cols-2 lg:items-center lg:gap-12 lg:py-[30px] lg:pr-8 lg:pl-0">
        <div class="w-full lg:hidden">{mobile_top}</div>
        <div class="hidden lg:block">{left_desktop}</div>
        <div class="flex w-full justify-center">{card}</div>
      </div>
    </section>'''


def login_card(inner):
    return card_shell(inner, "w-full max-w-[362px] p-[21px] lg:max-w-none lg:w-[469.333px] lg:p-[41px]")


def page_login():
    left = '''<div class="flex h-[300px] flex-col gap-6 px-5">
          <h1 class="h-[183px] w-[508px] font-brand text-[100px] leading-[0.81] text-coral">Welcome to My Unlimited</h1>
          <p class="w-[462px] text-2xl/8 font-semibold text-white">You've come to the right place to start saving big with 2-for-1 dining, coffees and experiences!</p></div>'''
    mob = '<div class="h-[175px]"><img src="{{a:my-unlimited-logo}}" alt="My Unlimited" class="h-[126px] w-[206.656px]" /></div>'
    inner = f'''<div class="flex flex-col gap-5">
          <div class="flex flex-col gap-[13px] lg:gap-2"><h2 class="text-[40px]/[56px] font-bold text-coral lg:text-[50px]/[60px]">2-for-1 Rewards</h2><div class="h-px bg-muted"></div></div>
          <form class="flex flex-col gap-[30px]" action="login-failed.html" method="get">
            <h3 class="text-2xl/8 font-semibold">Log in to start saving!</h3>
            <div class="flex flex-col gap-4">{field("Cell Phone Number", "+27 00 000 0000", "phone", "tel", radius="rounded-[5px]", last=True)}
            {cta("login", button=True, radius="rounded-[5px]")}</div>
          </form></div>'''
    return page("Log in – My Unlimited Rewards", "My Account", "  <main>\n    " + login_hero(left, mob, login_card(inner)) + "\n    " + stats() + "\n  </main>")


def page_login_failed():
    left = '''<div class="flex h-[434px] w-[584px] flex-col justify-center gap-6 px-5">
          <h1 class="h-[106px] font-brand text-[100px] leading-[0.81] text-coral">Oops!</h1>
          <p class="w-[423px] text-2xl/8 font-semibold text-white">It looks like there's an issue with your login or subscription. Let's get you back on track.</p></div>'''
    mob = '''<div class="flex flex-col gap-4 pb-8"><h1 class="font-brand text-[95px] leading-[0.81] text-coral">Oops!</h1>
          <p class="text-lg/7 font-semibold text-white">It looks like there's an issue with your login or subscription. Let's get you back on track.</p></div>'''
    inner = '''<div class="flex flex-col justify-center gap-5 lg:h-[296px]">
          <div class="text-xl/7 font-medium"><p>Simply call us on <a href="tel:0861990000" class="font-bold">0861 990 000</a> and we'll get you back up and running right away.</p><p class="mt-7">We're open Monday to Friday 7am - 7pm; Saturday 8am - 1pm</p></div>
          <a href="login.html" class="text-base/[0.8] font-bold text-coral">← Back to login</a></div>'''
    hero = login_hero(left, mob, login_card(inner)).replace("lg:pr-8 lg:pl-0", "lg:px-8")
    return page("Login problem – My Unlimited Rewards", "My Account", "  <main>\n    " + hero + "\n    " + stats() + "\n  </main>")


SPUR_DESC = [("p", "<p>Welcome to Spur Steak Ranches family &amp; kids restaurants. We offer sizzling burgers and steaks that the entire family can enjoy together, any day of the week .</p><p>We provide superior quality meals through outstanding food, service, cleanliness and value to each and every customer.</p>"),
             ("s", "Restaurant offer"),
             ("p", "<p>Buy one main meal and get up to R100 off your second main meal. Request your voucher to begin reaping the benefits.</p>")] + CALL + [CALL_LINE]

BOOT_DESC = [("p", "<p>There’s something timeless about a great coffee experience. Whether you’re meeting friends, taking a break from a busy day, or simply enjoying a quiet moment, coffee restaurants offer a warm and welcoming space to relax and recharge.</p><p class=\"mt-[26px]\">From rich, aromatic filter coffee to smooth cappuccinos, creamy lattes and indulgent hot chocolates, there is something to suit every taste. Paired with a light meal, sweet treat or hearty breakfast, a good cup of coffee turns any outing into a small daily pleasure.</p><p class=\"mt-[26px]\">With comfortable surroundings, inviting flavours and that unmistakable freshly brewed aroma, coffee restaurants remain the perfect spot to pause, connect and savour the moment.</p>"),
             ("s", "Restaurant offer"),
             ("p", "<p>Buy 1 get 1 free coffee, to the maximum value of R20.</p><p>The discounted offer is only available at participating branches.</p><p>Coffee voucher can be used once a day, everyday.</p><p>Don’t delay, secure your voucher and begin reaping the benefits.</p>")] + CALL + [CALL_LINE]

SPUR_LOGO = "absolute top-[0.5px] left-[7px] h-[95.5px] w-[81px] object-contain object-top"
BOOT_LOGO = "absolute inset-0 size-24 object-cover"
ACRO_LOGO = "absolute top-3 left-[5px] h-[72px] w-[87px] object-contain"


def boot_hero():
    return partner_hero("bootlegger-hero", None, "logo-bootlegger", BOOT_LOGO, "Bootlegger",
                        "There’s something timeless about a great coffee experience.", h_desk="lg:h-[500px]", pb="lg:pb-16")


def page_spur():
    hero = partner_hero("spur-hero-desktop", "spur-hero-mobile", "logo-spur", SPUR_LOGO, "spur", "That legendary Spur taste",
                        name_m="text-[96px]/[96px]", tag_w="lg:w-[305px]")
    side = voucher_sidebar("UP TO R100 OFF", "text-[45px]/[60px]", "Request your voucher code for Spur now!")
    return page("Spur – 2-for-1 Dining", "Dining", "  <main>\n    " + hero + "\n    " + content_grid(side, description("Spur", SPUR_DESC, back="dining.html")) + "\n  </main>")


def page_bootlegger():
    side = voucher_sidebar("R20 OFF", "text-[45px]/[60px] lg:text-[60px]/[60px]", "Request your voucher code for Bootlegger now!")
    return page("Bootlegger – 2-for-1 Coffee", "Coffee", "  <main>\n    " + boot_hero() + "\n    " + content_grid(side, description("Bootlegger", BOOT_DESC, back="coffee.html")) + "\n  </main>")


def page_voucher():
    card = card_shell(f'''<div class="flex flex-col gap-[30px] lg:flex-row lg:items-start">
          <div class="flex size-32 shrink-0 items-center justify-center rounded-[20px] bg-white p-4 shadow-[0_32px_64px_-12px_rgba(26,28,28,0.08)]"><div class="relative size-24 overflow-hidden"><img src="{{{{a:logo-bootlegger}}}}" alt="Bootlegger" class="absolute top-1.5 left-1.5 size-[84px] object-cover grayscale" /></div></div>
          <div class="flex min-w-0 flex-1 flex-col gap-2">
            <div class="flex items-center justify-between gap-4"><h3 class="text-[40px]/[48px] font-bold text-coral lg:text-[60px]/[60px]">R20 Bootlegger Voucher</h3>
              <a href="#" aria-label="Download voucher" class="shrink-0"><img src="{{{{a:icon-download}}}}" alt="" class="size-[29.6px]" /></a></div>
            <div class="h-px bg-muted"></div>
            <div class="flex min-h-[100px] flex-col justify-between gap-2"><p class="text-2xl/8 font-semibold tracking-wide">000001232744202</p>
              <div class="{P}"><p>When you buy two main meals you get up to R100 off your second meal!</p><p>Your dining voucher code is supplied below. We will email it to you, as well.</p></div></div>
          </div></div>''', "p-[21px] lg:p-[41px]")
    desc = f'''<div class="flex flex-col gap-6">{BACK.format(href="partner-bootlegger.html")}
          <h2 class="text-[40px]/[48px] font-bold text-black">Congratulations Sherwin Pillay</h2>
          <div class="max-w-[672px] {P}"><p>When you buy two main meals you get up to R100 off your second meal!</p><p>Your dining voucher code is supplied below. We will email it to you, as well.</p></div></div>'''
    sec = f'''<section class="mx-auto flex max-w-[1216px] flex-col px-5 pt-[60px] pb-10 lg:px-0">{desc}<div class="w-full pt-10 lg:w-[1053px]">{card}</div></section>'''
    return page("Your Bootlegger voucher", "Coffee", "  <main>\n    " + boot_hero() + "\n    " + sec + "\n  </main>")


EXP_STEPS = [("step-1", '<span class="relative h-[22.25px] w-[22.478px]"><span class="absolute inset-[-4.49%_-3.19%_-3.21%_-4.45%]"><img src="{{a:step-1}}" alt="" class="block size-full max-w-none" /></span></span>', "Choose your experience", "w-[183px]", "Browse the available options and find something you’ll love."),
             ("step-2", '<span class="relative h-3.5 w-[18px]"><span class="absolute inset-[-3.57%_-2.78%]"><img src="{{a:step-2}}" alt="" class="block size-full max-w-none" /></span></span>', "Book your experience", "w-[208px]", 'Secure your spot by booking on the partner page , or or you can call 010 143 7557, or WhatsApp<br />071 738 3238'),
             ("exp-step-3", '<img src="{{a:exp-step-3}}" alt="" class="aspect-[205/150] h-[22px]" />', "Get your confirmation", "w-[214px]", "Once a booking is confirmed, you may receive a voucher via email or SMS, depending on the partner."),
             ("exp-step-4", '<img src="{{a:exp-step-4}}" alt="" class="h-[30.742px] w-[28.6px]" />', "Enjoy the saving!", "w-[244px]", "Use your voucher (if required) and only pay for one experience.")]


def icon_inset(asset, w, h, inset):
    return f'<span class="relative {w} {h}"><span class="absolute inset-[{inset}]"><img src="{{{{a:{asset}}}}}" alt="" class="block size-full max-w-none" /></span></span>'


STEP1 = icon_inset("step-1", "w-[22.478px]", "h-[22.25px]", "-4.49%_-3.19%_-3.21%_-4.45%")
STEP2 = icon_inset("step-2", "w-[18px]", "h-3.5", "-3.57%_-2.78%")
STEP3 = '<img src="{{a:exp-step-3}}" alt="" class="aspect-[205/150] h-[22px]" />'


def listing_page(c):
    """Shared layout for the Dining / Coffee / Experiences partner listings."""
    pic = (f'<picture><source media="(min-width: 1024px)" srcset="{{{{a:{c["hero_d"]}}}}}" />'
           f'<img src="{{{{a:{c.get("hero_m") or c["hero_d"]}}}}}" alt="{c["hero_alt"]}" class="absolute inset-0 size-full object-cover" /></picture>')
    cards = "".join(f'<a href="{href}" class="block overflow-hidden rounded-[10px] bg-white shadow-card transition hover:-translate-y-0.5">'
                    f'<img src="{{{{a:{k}}}}}" alt="{alt}" class="aspect-[265/182] w-full object-cover" /></a>' for k, alt, href in c["cards"])
    steps = ""
    for i, (icon, title, w, body, body_m) in enumerate(c["steps"]):
        b = (f'<span class="lg:hidden">{body_m}</span><span class="hidden lg:inline">{body}</span>' if body_m else body)
        steps += (f'<li class="relative pt-[15px] lg:pt-12"><span aria-hidden="true" class="absolute top-[-116px] left-0 hidden font-brand text-[120px]/[192px] font-black text-coral/10 lg:block">0{i+1}</span>'
                  f'<div class="relative flex flex-col gap-2.5 lg:gap-6"><div class="flex items-center gap-4"><span class="flex size-12 shrink-0 items-center justify-center rounded-[10px] bg-coral">{icon}</span>'
                  f'<h4 class="{w} flex h-[70px] items-center text-2xl/[1.1] font-bold">{title}</h4></div><p class="text-base/[26px] text-[#57534e]">{b}</p></div></li>')
    return f'''  <main class="lg:pb-[13px]">
    <section class="relative flex h-[670px] items-end overflow-hidden bg-canvas lg:h-[500px] lg:items-center lg:px-8">
      {pic}
      <div class="absolute inset-0 bg-linear-to-t from-white/80 from-[16.166%] via-white/20 via-[63.729%] to-white/0 to-[91.686%] lg:bg-linear-to-r lg:from-0% lg:via-50% lg:to-100% {c["grad_d"]}"></div>
      <div class="relative mx-auto flex w-full max-w-[1216px] flex-col gap-6 px-5 py-5 lg:gap-[15px] lg:px-0 lg:py-0">
        <h1 class="font-brand text-[80px] leading-[0.81] text-coral {c["h1_d"]}">{c["h1"]}</h1>
        <div class="pt-4">{cta("Start Saving Today", "#partners")}</div>
      </div>
    </section>
    <section class="bg-divider px-[22px] pt-[41px] pb-[26px] lg:flex lg:h-[95px] lg:items-center lg:px-8 lg:py-5">
      <p class="mx-auto w-full max-w-[1216px] text-center text-xl/8 font-bold text-[#57534e] lg:pb-[15px] lg:text-left lg:text-2xl/8">{c["intro"]}</p>
    </section>
    <section id="partners" class="bg-canvas px-5 py-10 lg:px-8 {c["grid_py"]}">
      <div class="mx-auto grid max-w-[1216px] grid-cols-2 gap-x-4 gap-y-5 lg:grid-cols-[repeat(4,265px)] lg:gap-x-[50px] lg:gap-y-12">{cards}</div>
    </section>
    <section class="overflow-hidden bg-divider px-5 py-10">
      <div class="mx-auto flex max-w-[1216px] flex-col gap-5 lg:gap-20 lg:px-0">
        <h2 class="text-[60px]/[60px] font-bold">{c["how_title"]}</h2>
        <ol class="flex flex-col lg:grid lg:min-h-[284px] lg:grid-cols-4 lg:gap-16">{steps}</ol>
      </div>
    </section>
  </main>'''


def page_experiences():
    c = dict(hero_d="experiences-hero", hero_alt="Friends enjoying a zip line adventure",
             grad_d="lg:from-[rgba(65,64,66,0.32)] lg:via-[rgba(65,64,66,0.08)] lg:to-[rgba(65,64,66,0)]",
             h1="Do more of what you love for less!", h1_d="lg:w-[523px] lg:text-[100px]",
             intro="With your 2-for-1 experience benefit, you get to share the fun with someone and only pay for one.", grid_py="lg:py-[60px]",
             cards=[("exp-card-bounce", "Bounce", "#"), ("exp-card-beup", "be.UP Park", "#"), ("exp-card-acrobranch", "Acrobranch", "experience-acrobranch.html"),
                    ("exp-card-rush", "Rush", "#"), ("exp-card-totalninja", "Total Ninja", "#"), ("exp-card-wildx", "Wild X Adventures", "#")],
             how_title="How 2-for-1 Experiences works",
             steps=[(STEP1, "Choose your experience", "w-[183px]", "Browse the available options and find something you’ll love.", None),
                    (STEP2, "Book your experience", "w-[208px]", "Secure your spot by booking on the partner page , or or you can call 010 143 7557, or WhatsApp<br />071 738 3238", None),
                    (STEP3, "Get your confirmation", "w-[214px]", "Once a booking is confirmed, you may receive a voucher via email or SMS, depending on the partner.", None),
                    ('<img src="{{a:exp-step-4}}" alt="" class="h-[30.742px] w-[28.6px]" />', "Enjoy the saving!", "w-[244px]", "Use your voucher (if required) and only pay for one experience.", None)])
    return page("2-for-1 Experiences", "Experiences", listing_page(c))


def page_dining():
    c = dict(hero_d="dining-hero-desktop", hero_m="dining-hero-mobile", hero_alt="Burger and fries on a plate",
             grad_d="lg:from-white/32 lg:via-white/8 lg:to-white/0",
             h1="Enjoy your meal and let us help with the bill.", h1_d="lg:w-[508px] lg:text-[90px]",
             intro="With your 2-for-1 dining benefit, you can order what you want, knowing you’re saving in a big way.", grid_py="lg:py-10",
             cards=[("card-sweetbeet", "sweetbeet", "#"), ("card-muggandbean", "Mugg &amp; Bean", "#"), ("card-hussargrill", "The Hussar Grill", "#"), ("card-wimpy", "Wimpy", "#"),
                    ("card-spur", "Spur", "partner-spur.html"), ("card-rocomamas", "RocoMamas", "#"), ("card-panarottis", "Panarottis", "#"), ("card-nandos", "Nando’s", "#"),
                    ("card-johndorys", "John Dory’s", "#"), ("card-colcacchio", "Col’Cacchio", "#"), ("card-casabella", "Casa Bella", "#")],
             how_title="How 2-for-1 Dining works",
             steps=[(STEP1, "Choose your restaurant", "w-[220px]", "Browse our partner restaurants to find your next delicious meal.", None),
                    ('<img src="{{a:dining-step-2}}" alt="" class="hidden h-5 w-[26px] lg:block" />' + STEP2.replace('class="relative', 'class="relative lg:hidden'), "Get your voucher", "w-[208px]",
                     "Get a unique digital voucher on the partner page. Your voucher is valid for 72hours from issue.",
                     "Generate a unique digital voucher on the partner page, or you can call 010 143 7557, or WhatsApp 071 738 3238"),
                    (STEP3, "Get your discount", "w-[214px]", "Present your voucher either when you arrive or when settling your bill.", None),
                    ('<img src="{{a:dining-step-4}}" alt="" class="aspect-[156/150] h-[26px]" />', "Enjoy the saving!", "w-[244px]", "Your discount is applied when you pay. You’re welcome!", "Your discount is applied when you pay.")])
    return page("2-for-1 Dining", "Dining", listing_page(c))


def page_coffee():
    c = dict(hero_d="coffee-hero", hero_alt="Two cappuccinos with latte art",
             grad_d="lg:from-white/32 lg:via-white/8 lg:to-white/0",
             h1="Your daily cup just got better", h1_d="max-w-[340px] lg:max-w-none lg:w-[420px] lg:text-[100px]",
             intro="With your 2-for-1 coffee benefit, every second cup is covered, so you can enjoy more for less.", grid_py="lg:py-[60px]",
             cards=[("card-krispykreme", "Krispy Kreme", "#"), ("card-muggandbean", "Mugg &amp; Bean", "#"), ("card-steers", "Steers", "#"), ("card-wimpy", "Wimpy", "#"),
                    ("card-spur", "Spur", "partner-spur.html"), ("card-vidaecaffe", "vida e caffè", "#"), ("card-starbucks", "Starbucks", "#"), ("card-bootlegger", "Bootlegger", "partner-bootlegger.html")],
             how_title="How 2-for-1 Coffee works",
             steps=[(STEP1, "Choose your coffee spot", "w-[201px]", "Browse our partner locations across South Africa to find your favourite coffee spot.", None),
                    (STEP2, "Get your voucher", "w-[208px]", "Get a unique digital voucher on the partner page. Your voucher is valid for 72hours from issue.", None),
                    (STEP3, "Get your discount", "w-[214px]", "Present your voucher when you order your coffee.", None),
                    ('<img src="{{a:coffee-step-4}}" alt="" class="aspect-[188/150] h-4" />', "Enjoy the saving!", "w-[244px]", "Your discount is applied when you pay.", None)])
    return page("2-for-1 Coffee", "Coffee", listing_page(c))


ACRO_DESC = [("p", "<p>Get your adrenaline pumping with our Tree-Top Adventures &amp; Zip lines!</p><p>Slide, balance, jump, crawl, dash, swing or stroll – expect the unexpected from this wild experience that brings you a variety of twists, turns, dips and thrills.</p><p>Many of the obstacles are high up in the trees, thus requiring good balance and a strong mind for those who are afraid of heights.</p><p class=\"mt-[26px]\">Whether you are an individual or a group looking for the ultimate birthday, bachelor/ette, school outing or team building activity, Acrobranch will provide you with the best aerial adventure experience.</p>"),
             ("s", "Venue offer"),
             ("p", "<p>Buy any course and get the second one free up to a maximum of R100 off.</p><p>Request your voucher to ensure your savings.</p><p>The discounted offer is only available at participating branches.</p><p>Don’t delay, pick up the phone to secure your voucher and begin reaping the benefits.</p><p>Deal applies to a min.&amp; max. of 2 participant per voucher code.</p>")] + CALL + [CALL_LINE]


def acro_hero():
    return partner_hero("acrobranch-hero", None, "logo-acrobranch", ACRO_LOGO, "acrobranch",
                        "Experience the Ultimate Outdoor Adventure at Acrobranch – Expect the Unexpected!",
                        h_desk="lg:h-[500px]", pb="lg:pb-16", align="lg:items-start", tag_w="lg:w-[608px]")


def page_acrobranch():
    grid = content_grid(booking_sidebar("Acrobranch"), description("Acrobranch", ACRO_DESC, back="experiences.html"))
    return page("Acrobranch – 2-for-1 Experiences", "Experiences", "  <main>\n    " + acro_hero() + "\n    " + grid + "\n  </main>")


def page_booking():
    sec = f'''<section class="mx-auto flex max-w-[1216px] flex-col gap-6 px-5 pt-[60px] pb-10 lg:mb-10 lg:px-0">{BACK.format(href="experiences.html")}
      <h2 class="text-[40px]/[48px] font-bold text-black">Congratulations Sherwin Pillay!</h2>
      <p class="max-w-[656px] {P}">Your booking for 2 guests at Acrobranch on 30 April 2026 has been received.<br />Keep an eye out for your booking confirmation, which we’ll send via spillay34@gmail.com or 0726729147.</p>
    </section>'''
    return page("Booking received – Acrobranch", "Experiences", "  <main>\n    " + acro_hero() + "\n    " + sec + "\n  </main>")


def page_home():
    return page("My Unlimited Rewards – 2-for-1 Dining, Coffee &amp; Experiences", "Rewards", read("home_main.html"))


PAGES = {"index.html": page_home, "login.html": page_login, "login-failed.html": page_login_failed,
         "partner-spur.html": page_spur, "partner-bootlegger.html": page_bootlegger, "voucher-bootlegger.html": page_voucher,
         "experiences.html": page_experiences, "dining.html": page_dining, "coffee.html": page_coffee, "experience-acrobranch.html": page_acrobranch, "booking-confirmation.html": page_booking}

if __name__ == "__main__":
    for name, fn in PAGES.items():
        html = fn()
        html = re.sub(r"\{\{a:([\w-]+)\}\}", lambda m: A[m.group(1)], html)
        (OUT / name).write_text(html)
        print(f"{name:28s} {len(html):>6} bytes")
