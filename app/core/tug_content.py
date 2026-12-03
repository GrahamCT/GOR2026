"""Static copy for the TUG redesign (/benefits_new).

Mirrors the per-page dicts in design/tug/src/build.py (page_dining, page_coffee,
page_experiences, STEP*). When the customer changes copy there, change it here.
Icons are asset keys / small HTML snippets exactly as in build.py.
"""

PREFIX = "/benefits_new"

# icon_inset() / STEP1..3 from build.py
STEP1 = '<span class="relative w-[22.478px] h-[22.25px]"><span class="absolute inset-[-4.49%_-3.19%_-3.21%_-4.45%]"><img src="{step-1}" alt="" class="block size-full max-w-none" /></span></span>'
STEP2 = '<span class="relative w-[18px] h-3.5"><span class="absolute inset-[-3.57%_-2.78%]"><img src="{step-2}" alt="" class="block size-full max-w-none" /></span></span>'
STEP3 = '<img src="{exp-step-3}" alt="" class="aspect-[205/150] h-[22px]" />'

# Step tuples: (icon_html, title, title_width, body, body_mobile_or_None)
CATEGORIES = {
    "dining": dict(
        id=1, nav="Dining", title="2-for-1 Dining",
        hero_d="dining-hero-desktop", hero_m="dining-hero-mobile", hero_alt="Burger and fries on a plate",
        grad_d="lg:from-white/32 lg:via-white/8 lg:to-white/0",
        h1="Enjoy your meal and let us help with the bill.", h1_d="lg:w-[508px] lg:text-[90px]",
        intro="With your 2-for-1 dining benefit, you can order what you want, knowing you’re saving in a big way.",
        grid_py="lg:py-10",
        how_title="How 2-for-1 Dining works",
        steps=[
            (STEP1, "Choose your restaurant", "w-[220px]", "Browse our partner restaurants to find your next delicious meal.", None),
            ('<img src="{dining-step-2}" alt="" class="hidden h-5 w-[26px] lg:block" />' + STEP2.replace('class="relative', 'class="relative lg:hidden'),
             "Get your voucher", "w-[208px]",
             "Get a unique digital voucher on the partner page. Your voucher is valid for 72hours from issue.",
             "Generate a unique digital voucher on the partner page, or you can call 010 143 7557, or WhatsApp 071 738 3238"),
            (STEP3, "Get your discount", "w-[214px]", "Present your voucher either when you arrive or when settling your bill.", None),
            ('<img src="{dining-step-4}" alt="" class="aspect-[156/150] h-[26px]" />', "Enjoy the saving!", "w-[244px]",
             "Your discount is applied when you pay. You’re welcome!", "Your discount is applied when you pay."),
        ],
        # partner page / voucher copy
        offer_headline="UP TO R100 OFF", voucher_value="R100", offer_label_default="Restaurant offer",
        voucher_copy=["When you buy two main meals you get up to R100 off your second meal!",
                      "Your dining voucher code is supplied below. We will email it to you, as well."],
    ),
    "coffee": dict(
        id=2, nav="Coffee", title="2-for-1 Coffee",
        hero_d="coffee-hero", hero_m=None, hero_alt="Two cappuccinos with latte art",
        grad_d="lg:from-white/32 lg:via-white/8 lg:to-white/0",
        h1="Your daily cup just got better", h1_d="max-w-[340px] lg:max-w-none lg:w-[420px] lg:text-[100px]",
        intro="With your 2-for-1 coffee benefit, every second cup is covered, so you can enjoy more for less.",
        grid_py="lg:py-[60px]",
        how_title="How 2-for-1 Coffee works",
        steps=[
            (STEP1, "Choose your coffee spot", "w-[201px]", "Browse our partner locations across South Africa to find your favourite coffee spot.", None),
            (STEP2, "Get your voucher", "w-[208px]", "Get a unique digital voucher on the partner page. Your voucher is valid for 72hours from issue.", None),
            (STEP3, "Get your discount", "w-[214px]", "Present your voucher when you order your coffee.", None),
            ('<img src="{coffee-step-4}" alt="" class="aspect-[188/150] h-4" />', "Enjoy the saving!", "w-[244px]", "Your discount is applied when you pay.", None),
        ],
        offer_headline="R20 OFF", voucher_value="R20", offer_label_default="Restaurant offer",
        voucher_copy=["You will receive up to R20 off your beverage.",
                      "Your coffee voucher code is supplied below. We will email it to you, as well."],
    ),
    "experiences": dict(
        id=3, nav="Experiences", title="2-for-1 Experiences",
        hero_d="experiences-hero", hero_m=None, hero_alt="Friends enjoying a zip line adventure",
        grad_d="lg:from-[rgba(65,64,66,0.32)] lg:via-[rgba(65,64,66,0.08)] lg:to-[rgba(65,64,66,0)]",
        h1="Do more of what you love for less!", h1_d="lg:w-[523px] lg:text-[100px]",
        intro="With your 2-for-1 experience benefit, you get to share the fun with someone and only pay for one.",
        grid_py="lg:py-[60px]",
        how_title="How 2-for-1 Experiences works",
        steps=[
            (STEP1, "Choose your experience", "w-[183px]", "Browse the available options and find something you’ll love.", None),
            (STEP2, "Book your experience", "w-[208px]", "Secure your spot by booking on the partner page , or or you can call 010 143 7557, or WhatsApp<br />071 738 3238", None),
            (STEP3, "Get your confirmation", "w-[214px]", "Once a booking is confirmed, you may receive a voucher via email or SMS, depending on the partner.", None),
            ('<img src="{exp-step-4}" alt="" class="h-[30.742px] w-[28.6px]" />', "Enjoy the saving!", "w-[244px]", "Use your voucher (if required) and only pay for one experience.", None),
        ],
        offer_headline="Make a booking", voucher_value="", offer_label_default="Venue offer",
        voucher_copy=[],
    ),
}

CATEGORY_BY_ID = {c["id"]: slug for slug, c in CATEGORIES.items()}

# build.py NAV, minus "My Account" (hidden for now)
NAV = [("Rewards", f"{PREFIX}/home")] + [(c["nav"], f"{PREFIX}/{slug}") for slug, c in CATEGORIES.items()]
