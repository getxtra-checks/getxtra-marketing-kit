from gym_management_fitness_system import FOLDER, NAME, SUBTITLE, SUBTITLE_HI, MARK, ACCENT, ACCENT_BRIGHT, CTA_IG, TAGS
FIRST = 9
# Gym Management & Fitness System, round 2 (owner, 27 Dec 2026): reel-09..reel-16 and post-09..post-16, for after February.
# Facts only from the product's README.md, how-install.md and CHANGELOG.md (2.0.0). Voice: edge-tts hi-IN-MadhurNeural.
# Reels: no handle, no label, no logo, no name card. Every hook, feature and slide heading is new against round 1
# (gym_management_fitness_system.py). No health or weight-loss promises anywhere.

REELS = [
  # 1 ig-getxtra.store: before/after of one daily task (booking a group class)
  dict(id="reel-09", style="editorial", feature="Before and after: booking a group class", scenes=[
    dict(id="hook", type="hero", label="Before / after", heading="Booking a group class, before and after.", tagline="क्लास की बुकिंग, पहले और अब।",
         say="जिम में ग्रुप क्लास की बुकिंग। पहले कैसे होती थी, और अब कैसे होती है।"),
    dict(id="sheet", type="compare", was="Before: names on a paper sheet.", now="After: bookings in the class timetable.",
         say="पहले काग़ज़ पर नाम लिखे जाते थे। अब टाइम टेबल में सीधी बुकिंग।"),
    dict(id="full", type="compare", was="Before: a full class meant saying no.", now="After: a waitlist for the full class.",
         say="पहले क्लास भर गई, तो मना करना पड़ता था। अब भरी क्लास के लिए वेटलिस्ट।"),
    dict(id="photo", type="compare", was="Before: the timetable sent as a photo.", now="After: this week's timetable on your website.",
         say="पहले टाइम टेबल की फ़ोटो भेजी जाती थी। अब हफ़्ते का टाइम टेबल जिम की वेबसाइट पर।"),
    dict(id="phone", type="compare", was="Before: members phoned the desk to book.", now="After: the Book tab in the member app.",
         say="पहले बुकिंग के लिए डेस्क पर फ़ोन। अब मेंबर ऐप में बुक टैब।"),
    dict(id="roster", type="compare", was="Before: a guess at who would turn up.", now="After: the class roster on screen.",
         say="पहले अंदाज़ा लगाते थे कि कौन आएगा। अब क्लास का रोस्टर स्क्रीन पर।"),
    CTA_IG]),
  # 2 ig-getxtrascripts: one module explained for a developer (online payments and auto-renewal)
  dict(id="reel-10", style="bold", feature="For developers: the payments and auto-renewal module", scenes=[
    dict(id="hook", type="hero", label="For developers", heading="One module: payments and auto-renewal.", tagline="पेमेंट का मॉड्यूल, अंदर से।",
         say="डेवलपर्स के लिए आज एक मॉड्यूल। ऑनलाइन पेमेंट और ऑटो रिन्यूअल।"),
    dict(id="gw", type="checklist", label="Gateways", heading="On payment links and the app's Pay now.", items=["Razorpay, Stripe, Cashfree", "PhonePe, PayU, PayPal", "And UPI"],
         say="पेमेंट लिंक पर रेज़रपे, स्ट्राइप, कैशफ़्री, फ़ोन पे, पे यू, पेपाल और यू पी आई।"),
    dict(id="where", type="point", label="Settings", heading="Billing & shop → Online payments.", body="Cashfree has its own screen, a key test and its webhook.",
         say="बिलिंग एंड शॉप में ऑनलाइन पेमेंट्स। कैशफ़्री की अपनी स्क्रीन, की टेस्ट और वेबहुक।"),
    dict(id="mandate", type="point", label="Mandates", heading="Auto-renewal runs on Razorpay Subscriptions.", body="UPI AutoPay or a card mandate, turned on in the app.",
         say="ऑटो रिन्यूअल रेज़रपे सब्सक्रिप्शन्स से। यू पी आई ऑटोपे या कार्ड मैंडेट, मेंबर ऐप से चालू।"),
    dict(id="once", type="point", label="Each charge", heading="One renewal per payment, with its invoice.", body="Each charge renews once, with a GST invoice and receipt.",
         say="हर चार्ज पर एक ही बार रिन्यूअल, जी एस टी इनवॉइस और रसीद के साथ।"),
    dict(id="fail", type="point", label="Failure path", heading="A failed charge sends a payment link.", body="The desk is told. No renewal reminders while a mandate runs.",
         say="चार्ज फ़ेल हुआ, तो मेंबर को पेमेंट लिंक और डेस्क को खबर।"),
    dict(id="tests", type="checklist", label="Data and tests", heading="New tables, no new PHP extension.", items=["Migrations add the tables", "GymPayTest, unit and HTTP", "Erasure waits for cancellation"],
         say="माइग्रेशन नई टेबल जोड़ते हैं, नया एक्सटेंशन नहीं चाहिए। टेस्ट यूनिट और एच टी टी पी दोनों।"),
    CTA_IG]),
  # 3 ig-kamleshchopra7611: first person, 5 things I check every morning (the owner)
  dict(id="reel-11", style="tweet", feature="An owner's five checks every morning", scenes=[
    dict(id="hook", type="hero", heading="5 things I check every morning.", tagline="हर सुबह की मेरी पाँच चीज़ें।",
         say="मैं जिम चलाता हूँ। हर सुबह ये पाँच चीज़ें सबसे पहले देखता हूँ।"),
    dict(id="dash", type="point", heading="One: the dashboard, with my tea.", body="Dashboards, reports and smart lists, in one place.",
         say="पहली, डैशबोर्ड। रिपोर्ट्स और स्मार्ट लिस्ट्स, चाय के साथ।"),
    dict(id="dues", type="point", heading="Two: the dues page.", body="Dues reminders now skip inactive members.",
         say="दूसरी, ड्यूज़ पेज। अब इनएक्टिव मेंबर्स को बकाया रिमाइंडर नहीं जाते।"),
    dict(id="follow", type="point", heading="Three: today's follow-ups.", body="Leads and free trials waiting for a call.",
         say="तीसरी, आज के फ़ॉलो अप। लीड्स और फ़्री ट्रायल वाले, जिन्हें कॉल करना है।"),
    dict(id="inbox", type="point", heading="Four: the WhatsApp inbox.", body="I assign each conversation, then close it.",
         say="चौथी, व्हाट्सऐप इनबॉक्स। हर बातचीत किसी को असाइन, फिर बंद।"),
    dict(id="lockers", type="point", heading="Five: the locker map.", body="Assignments, reminders, and lockers to release.",
         say="पाँचवीं, लॉकर मैप। किसका लॉकर किसके पास, और कौन सा खाली करना है।"),
    CTA_IG]),
  # 4 fb-code-primex: the questions buyers ask, answered
  dict(id="reel-12", style="bold", feature="Five buyer questions about the door and staff", scenes=[
    dict(id="hook", type="hero", label="Buyers ask", heading="Five questions gym owners ask us.", tagline="सवाल आपके, जवाब गाइड से।",
         say="जिम मालिक हमसे जो पाँच सवाल पूछते हैं, उनके जवाब।"),
    dict(id="q1", type="point", label="Question 1", heading="Will it work with my fingerprint machine?", body="The guide covers fingerprint, face and RFID terminals.",
         say="फ़िंगरप्रिंट मशीन चलेगी? गाइड में फ़िंगरप्रिंट, फ़ेस और आर एफ आई डी टर्मिनल के नोट्स हैं।"),
    dict(id="q2", type="point", label="Question 2", heading="Can one system run all my branches?", body="Branches, legal entities and number series, with staff limits.",
         say="कई ब्रांच हैं? ब्रांच, लीगल एंटिटी और नंबर सीरीज़, सब एक सिस्टम में।"),
    dict(id="q3", type="point", label="Question 3", heading="What if the internet drops at the door?", body="There is an offline kiosk; the trainers' staff app works offline.",
         say="दरवाज़े पर इंटरनेट गया तो? ऑफ़लाइन कियॉस्क है, और ट्रेनर का ऐप भी ऑफ़लाइन चलता है।"),
    dict(id="q4", type="point", label="Question 4", heading="Does my front desk see everything?", body="Ready roles give the desk the daily work; you can change them.",
         say="क्या डेस्क सब देखेगी? तैयार रोल्स में डेस्क को रोज़ का काम, बदलाव आपके हाथ में।"),
    dict(id="q5", type="point", label="Question 5", heading="What about SMS and DLT?", body="WhatsApp and SMS with DLT have their own guide page.",
         say="एस एम एस और डी एल टी? व्हाट्सऐप और एस एम एस का पूरा गाइड पेज है।"),
    CTA_IG]),
  # 5 fb-getxtra-store: a tour of one screen at a time
  dict(id="reel-13", style="showcase", feature="An admin tour, one screen at a time", scenes=[
    dict(id="hook", type="hero", heading="The admin, one screen at a time.", tagline="एक एक स्क्रीन, पूरा जिम।",
         say="चलिए एडमिन की सैर करते हैं, एक बार में एक स्क्रीन।"),
    dict(id="rewards", type="cards", label="Leads & messages → Rewards", heading="The Rewards screen.", items=[["Streaks", "weekly, from check-ins"], ["Badges", "13 to earn"], ["Points", "into the wallet"]],
         say="रिवॉर्ड्स स्क्रीन। चेक इन से हफ़्ते की स्ट्रीक, तेरह बैज, और पॉइंट्स वॉलेट में।"),
    dict(id="po", type="cards", label="Billing & shop → Purchase orders", heading="The Purchase orders screen.", items=[["Low stock", "start from it"], ["Print", "the order"], ["Receive", "straight into stock"]],
         say="परचेज़ ऑर्डर स्क्रीन। कम स्टॉक से ऑर्डर बनाइए, प्रिंट कीजिए, और माल सीधे स्टॉक में।"),
    dict(id="coach", type="cards", label="Training & classes → Coach", heading="The Coach screen.", items=[["Plan drafts", "from your library"], ["FAQ chatbot", "website and app"], ["At-risk members", "suggested messages"]],
         say="कोच स्क्रीन। प्लान ड्राफ़्ट, एफ़ ए क्यू चैटबॉट, और जोखिम वाले मेंबर्स के लिए मैसेज।"),
    dict(id="roles", type="cards", label="Admin → Roles", heading="The Roles screen.", items=[["Ready roles", "for each job"], ["Branch managers", "get every area"], ["Your changes", "always stay"]],
         say="रोल्स स्क्रीन। हर काम का तैयार रोल, और आपके अपने बदलाव बने रहते हैं।"),
    dict(id="auto", type="cards", label="Billing & shop → Auto-renewals", heading="The Auto-renewals screen.", items=[["List", "every mandate"], ["Check", "each one's state"], ["Cancel", "when needed"]],
         say="ऑटो रिन्यूअल स्क्रीन। हर मैंडेट की लिस्ट, जाँच, और ज़रूरत हो तो कैंसल।"),
    CTA_IG]),
  # 6 fb-getxtra-store-updatess: tips and shortcuts most users miss
  dict(id="reel-14", style="editorial", feature="Five shortcuts most users miss", scenes=[
    dict(id="hook", type="hero", label="Tips", heading="Five shortcuts most gym owners miss.", tagline="छोटी ट्रिक्स, रोज़ का आराम।",
         say="ये पाँच छोटी ट्रिक्स ज़्यादातर लोग मिस कर देते हैं।"),
    dict(id="tour", type="point", label="Tip 1", heading="Press ? for a guided tour.", body="The ? button in the top bar, in English and Hindi.",
         say="ऊपर की बार में सवाल वाला बटन दबाइए। हिंदी और अंग्रेज़ी में गाइडेड टूर।"),
    dict(id="cards", type="point", label="Tip 2", heading="On a phone, tables turn into cards.", body="Sort and filter them there too.",
         say="फ़ोन पर टेबल कार्ड बन जाती हैं, और वहीं सॉर्ट और फ़िल्टर भी।"),
    dict(id="bulk", type="point", label="Tip 3", heading="Act on 200 members at once.", body="Bulk message, extend or export, up to 200.",
         say="एक साथ दो सौ मेंबर्स तक को मैसेज, एक्सटेंड या एक्सपोर्ट।"),
    dict(id="charts", type="point", label="Tip 4", heading="Read charts with the arrow keys.", body="Values also show under the pointer.",
         say="चार्ट की वैल्यू ऐरो कीज़ से पढ़िए, या पॉइंटर रखकर।"),
    dict(id="unpair", type="point", label="Tip 5", heading="Hold 3 seconds to unpair the kiosk.", body="Then confirm, so a member's tap can't unpair it.",
         say="कियॉस्क अनपेयर करना है? बटन तीन सेकंड दबाइए, फिर कन्फ़र्म कीजिए।"),
    CTA_IG]),
  # 7 fb-kamlesh-chopra: a checklist before you choose gym software
  dict(id="reel-15", style="tweet", feature="Checklist: before you choose gym software", scenes=[
    dict(id="hook", type="hero", heading="Before you choose gym software, check this.", tagline="चुनने से पहले, ये सूची।",
         say="जिम सॉफ्टवेयर चुनने से पहले, ये सूची एक बार ज़रूर देखिए।"),
    dict(id="door", type="checklist", heading="At the door, does it have:", items=["Pass, RFID, fingerprint, face", "A kiosk on a tablet", "Turnstiles and relays"],
         say="दरवाज़े पर पास, आर एफ आई डी, फ़िंगरप्रिंट, फ़ेस, कियॉस्क और टर्नस्टाइल।"),
    dict(id="money", type="checklist", heading="For the money, does it have:", items=["GST invoices and receipts", "Credit notes done right", "UPI AutoPay renewals"],
         say="पैसों के लिए जी एस टी इनवॉइस, क्रेडिट नोट और यू पी आई ऑटोपे।"),
    dict(id="staff", type="checklist", heading="For your staff, does it have:", items=["Roles for each job", "Approvals for refunds", "Limits by branch"],
         say="स्टाफ़ के लिए रोल्स, रिफ़ंड पर अप्रूवल, और ब्रांच की सीमा।"),
    dict(id="members", type="checklist", heading="For members, does it have:", items=["Their own app", "Freezes from the phone", "Class bookings and waitlists"],
         say="मेंबर्स के लिए अपना ऐप, फ़ोन से फ़्रीज़, और क्लास की बुकिंग।"),
    dict(id="data", type="checklist", heading="For their data, does it have:", items=["A DPDP checklist", "Health data rules", "Download and erasure"],
         say="उनके डेटा के लिए डी पी डी पी चेकलिस्ट, हेल्थ डेटा के नियम, डाउनलोड और इरेज़र।"),
    CTA_IG]),
  # 8 fb-bhakti-bhavna: calm, people-first, for staff and families (Hindi-first)
  dict(id="reel-16", style="editorial", feature="Ease for the staff and member families", scenes=[
    dict(id="hook", type="hero", label="स्टाफ़ और परिवार", heading="स्टाफ़ को सुकून, परिवारों को भरोसा।", tagline="Calm for the team, trust for families.",
         say="जिम में स्टाफ़ भी अपने हैं, और सदस्यों के परिवार भी।"),
    dict(id="roles", type="point", label="स्टाफ़", heading="हर किसी को उसका अपना काम।", body="Ready roles: the desk gets daily work, trainers the Coach helpers.",
         say="तैयार रोल्स में डेस्क को रोज़ का काम, और ट्रेनर्स को कोच के हेल्पर।"),
    dict(id="pass", type="point", label="दरवाज़ा", heading="पास दिखाते समय स्क्रीन बंद नहीं।", body="The member app keeps the screen on while the pass is open.",
         say="पास खुला हो, तो मेंबर ऐप फ़ोन की स्क्रीन बंद नहीं होने देता।"),
    dict(id="green", type="point", label="सदस्य", heading="अच्छी खबर, हरे रंग में।", body="Pass ready or freeze requested shows in green, not red.",
         say="पास तैयार या फ़्रीज़ की रिक्वेस्ट, ये अच्छी खबरें अब हरे रंग में।"),
    dict(id="machine", type="point", label="मशीनें", heading="ख़राब मशीन की खबर, फ़ोटो के साथ।", body="Members report a broken machine from the app, with a photo.",
         say="कोई मशीन ख़राब हो, तो सदस्य ऐप से फ़ोटो के साथ बता सकते हैं।"),
    dict(id="help", type="point", label="मदद", heading="सवाल का जवाब, ऐप में ही।", body="Help chat in the member app, and an optional FAQ chatbot.",
         say="ऐप में ही हेल्प चैट, और चाहें तो एफ़ ए क्यू चैटबॉट।"),
    CTA_IG]),
]

# The 8 account carousels (post-09..post-16), one per account in the fixed order; seven slides each, every slide its own.
SMALL = "लिंक बायो में है · Save & share"
POSTS = [
  # 1 ig-getxtra.store: before/after of one daily task (giving a workout plan)
  dict(account="ig-getxtra.store", feature="Before and after: handing out a workout plan",
       caption="Workout plans that don't live on loose paper.\nप्लान काग़ज़ पर नहीं, ऐप में।\n\nTrainers assign plans from the staff app, and members follow them with a rest timer.\nSwipe →",
       slides=[
    dict(type="hero", label="Before / after", heading="Handing a member a workout plan.", tagline="प्लान देने का नया तरीका।"),
    dict(type="point", label="01 · Before", heading="Before: a plan on loose paper.", body="The plan is written out by hand, and the member has to keep that one sheet safe.", pill="काग़ज़ खो जाता है"),
    dict(type="point", label="02 · After", heading="After: assigned from the trainer's phone.", body="In the staff app's Clients tab, the trainer assigns a plan to a client, even offline.", pill="फ़ोन से प्लान"),
    dict(type="point", label="03 · Train", heading="The member follows it with a timer.", body="The member app's Train tab has a workout player with a rest timer.", pill="आराम का टाइमर"),
    dict(type="point", label="04 · Print", heading="Paper only if the member wants it.", body="Workout and diet plan prints come from Operations, next to the member ID card.", pill="चाहें तो प्रिंट"),
    dict(type="checklist", label="05 · Progress", heading="Then the progress shows itself.", items=["Charts of weight and workouts", "Measurements, also as tables", "Before-and-after photos"]),
    dict(type="cta", heading="Plans, off <span class='hl'>paper</span>", q="How do your trainers share plans?", hq="आपके ट्रेनर प्लान कैसे देते हैं? कमेंट में बताइए।", save="Comment GETXTRA", small=SMALL)]),
  # 2 ig-getxtrascripts: one module explained for a developer (the door)
  dict(account="ig-getxtrascripts", feature="For developers: inside the door module",
       caption="The door module, for developers.\nदरवाज़े का मॉड्यूल, अंदर से।\n\nCheck-in, the signed member pass, the kiosk and the door hardware, with tests for each part.\nSwipe →",
       slides=[
    dict(type="hero", label="For developers", heading="Inside the door module.", tagline="चेक इन कैसे बना है।"),
    dict(type="point", label="01 · Where", heading="Admin → Gym → Door.", body="Check-in, the member pass and the kiosk live here, and the front-desk guide prints from this screen.", pill="एक ही स्क्रीन"),
    dict(type="point", label="02 · Pass", heading="A signed pass, with tested rules.", body="The door rules and the signed member pass have their own tests, next to the kiosk and webhook tests.", pill="साइन किया पास"),
    dict(type="cards", label="03 · Hardware", heading="What it connects to.", items=[["Terminals", "fingerprint, face, RFID"], ["Turnstiles", "and relays"], ["Kiosk", "a paired tablet"]]),
    dict(type="point", label="04 · Kiosk", heading="A kiosk that ignores stray taps.", body="Unpair needs a 3-second hold and a confirmation; the kiosk script has its own test.", pill="गलती से अनपेयर नहीं"),
    dict(type="checklist", label="05 · Roadmap", heading="Still to come, said plainly.", items=["Live push of named devices", "The browser relay", "E-invoice (IRN)"]),
    dict(type="cta", heading="Built for the <span class='hl'>door</span>", q="Wiring a gym's door hardware?", hq="डोर हार्डवेयर लगाना है? कमेंट कीजिए।", save="Comment GETXTRA", small=SMALL)]),
  # 3 ig-kamleshchopra7611: first person, 5 things I check every morning (a branch manager)
  dict(account="ig-kamleshchopra7611", feature="A branch manager's five morning checks",
       caption="Five things I look at before the gym fills up.\nसुबह की मेरी पाँच जाँच।\n\nApprovals, classes, machines, stock and renewals, all checked from one admin.\nSwipe →",
       slides=[
    dict(type="hero", label="My morning", heading="5 things I check before the rush.", tagline="ब्रांच मैनेजर की सुबह।"),
    dict(type="point", label="01 · Approvals", heading="Approvals waiting for me.", body="Refunds, discounts and freezes beyond the plan's rules come to me for approval.", pill="मेरी मंज़ूरी"),
    dict(type="point", label="02 · Classes", heading="Today's class rosters.", body="Who booked each group class, and who is on the waitlist.", pill="आज की क्लास"),
    dict(type="point", label="03 · Machines", heading="The equipment register.", body="Service schedule, service log and faults, including machines members reported with a photo.", pill="मशीनों का हाल"),
    dict(type="point", label="04 · Shop", heading="Low stock in the shop.", body="A purchase order starts from low stock, and goods are received straight into stock.", pill="स्टॉक पूरा"),
    dict(type="point", label="05 · Renewals", heading="Any auto-renewal that failed.", body="A failed charge tells the desk, and the member already has a payment link.", pill="कोई रिन्यूअल न छूटे"),
    dict(type="cta", heading="My mornings, <span class='hl'>clear</span>", q="What do you check first?", hq="आप सुबह सबसे पहले क्या देखते हैं?", save="Comment GETXTRA", small=SMALL)]),
  # 4 fb-code-primex: the questions buyers ask, answered
  dict(account="fb-code-primex", feature="Buyer questions, answered from the guide",
       caption="The questions gym owners ask before buying.\nख़रीदने से पहले के सवाल।\n\nGST, corporate accounts, refunds, the shop and the install, each answered from the guide.\nSwipe →",
       slides=[
    dict(type="hero", label="Buyers ask", heading="Asked before buying, answered plainly.", tagline="आपके सवाल, सीधे जवाब।"),
    dict(type="point", label="01 · GST", heading="“Does it make GST invoices?”", body="Yes: invoices, receipts and credit notes. One invoice download covers up to 366 days, a financial year.", pill="GST बिल तैयार"),
    dict(type="point", label="02 · Corporate", heading="“Can I sell to companies?”", body="Plans come with prices, add-ons, offers and corporate accounts.", pill="कंपनी के खाते"),
    dict(type="point", label="03 · Refunds", heading="“Who can give a refund?”", body="Refunds, freezes and discounts can need an approval; the guide covers approvals and security.", pill="मंज़ूरी के साथ"),
    dict(type="point", label="04 · Shop", heading="“Can I sell supplements too?”", body="The shop sells supplements, shakes and merchandise, with purchase orders and vendors.", pill="जिम की दुकान"),
    dict(type="point", label="05 · Install", heading="“Can I install it myself?”", body="On cPanel: create a database, upload the ZIP, open /install/, then add one cron line.", pill="दस मिनट की गाइड"),
    dict(type="cta", heading="Ask us <span class='hl'>anything</span>", q="What would you ask before buying?", hq="आपका सवाल क्या है? कमेंट में लिखिए।", save="Comment GETXTRA", small=SMALL)]),
  # 5 fb-getxtra-store: a tour of one screen at a time (the gym website)
  dict(account="fb-getxtra-store", feature="A tour of the gym's own website",
       caption="Your gym's website, one section at a time.\nजिम की अपनी वेबसाइट।\n\nSections, trainers, the timetable, stories and review requests, all set from the admin.\nSwipe →",
       slides=[
    dict(type="hero", label="Screen tour", heading="The gym website, section by section.", tagline="एक एक हिस्सा, ध्यान से।"),
    dict(type="cards", label="01 · Top", heading="The top of the page.", items=[["Hero", "a photo or video"], ["Sections", "in your order"], ["Links", "branch WhatsApp and map"]]),
    dict(type="cards", label="02 · People", heading="The faces behind it.", items=[["Trainers", "their own profiles"], ["Stories", "photos only with consent"], ["Gallery", "the gym's photos"]]),
    dict(type="cards", label="03 · Tools", heading="Useful for a visitor.", items=[["Timetable", "this week's classes"], ["Calculator", "BMI and calories"], ["Questions", "your own FAQ"]]),
    dict(type="point", label="04 · Reviews", heading="Google reviews, asked at the right time.", body="After the Nth visit or a renewal, with consent offered, and once in 180 days.", pill="सहमति से, एक बार"),
    dict(type="point", label="05 · Setup", heading="Set it all in one place.", body="Admin → Branches & staff → Website. Member stories carry no health claims.", pill="सेहत के दावे नहीं"),
    dict(type="cta", heading="Your gym, <span class='hl'>online</span>", q="Does your gym have a site yet?", hq="आपके जिम की वेबसाइट है? कमेंट कीजिए।", save="Comment GETXTRA", small=SMALL)]),
  # 6 fb-getxtra-store-updatess: tips and shortcuts most users miss
  dict(account="fb-getxtra-store-updatess", feature="Tips from 2.0.0 that are easy to miss",
       caption="Small tips from the 2.0.0 guide.\nछोटी बातें, रोज़ का काम।\n\nShortcuts and settings from the update that are easy to miss.\nSwipe →",
       slides=[
    dict(type="hero", label="Store Updates · Tips", heading="Tips hiding in the 2.0.0 update.", tagline="जो अक्सर छूट जाता है।"),
    dict(type="point", label="01 · Search", heading="Ctrl+K, from any page.", body="Ctrl+K finds pages and members, so nobody scrolls through the menu or the member list.", pill="सीधे खोजें"),
    dict(type="point", label="02 · Invoices", heading="Download invoices a year at once.", body="One invoice download covers at most 366 days, so pick one financial year.", pill="पूरा साल एक साथ"),
    dict(type="point", label="03 · Campaigns", heading="Test first, then send the winner.", body="A/B campaigns take a second text and a test group, then send the winner to the rest.", pill="पहले जाँच"),
    dict(type="point", label="04 · WhatsApp", heading="Mind the 24-hour window.", body="In the WhatsApp inbox, free text works inside 24 hours; approved templates after it.", pill="चौबीस घंटे का नियम"),
    dict(type="point", label="05 · Payments", heading="Test the Cashfree keys first.", body="Admin → Billing & shop → Online payments has a key test and the Cashfree webhook.", pill="पहले टेस्ट"),
    dict(type="cta", heading="Use the <span class='hl'>shortcuts</span>", q="Which tip was new to you?", hq="कौन सी टिप नई लगी? कमेंट में बताइए।", save="Comment GETXTRA", small=SMALL)]),
  # 7 fb-kamlesh-chopra: a checklist before you choose gym software
  dict(account="fb-kamlesh-chopra", feature="A checklist before choosing gym software",
       caption="Before you pick gym software, tick these.\nचुनने से पहले यह सूची।\n\nHosting, payments, new leads, the training floor and the guide, checked one by one.\nSwipe →",
       slides=[
    dict(type="hero", label="Checklist", heading="Choosing gym software? Start with this list.", tagline="पहले सूची, फिर फ़ैसला।"),
    dict(type="checklist", label="01 · Hosting", heading="Will it run on your hosting?", items=["Ordinary cPanel hosting", "PHP 8.1 or newer", "One cron line", "No Composer, Node.js or SSH"]),
    dict(type="checklist", label="02 · Payments", heading="Which payment options are built in?", items=["Razorpay, Stripe, Cashfree", "PhonePe, PayU, PayPal, UPI", "UPI AutoPay or card mandate", "Upgrades paid online"]),
    dict(type="checklist", label="03 · Leads", heading="Where do new leads come from?", items=["Your own gym website", "Facebook and Instagram lead ads", "The WhatsApp inbox", "A referral leaderboard"]),
    dict(type="checklist", label="04 · Floor", heading="Does it cover the training floor?", items=["Personal training and commissions", "Group classes with waitlists", "Workouts, diet and measurements", "A staff app for trainers"]),
    dict(type="checklist", label="05 · Guide", heading="Is there a guide your staff can read?", items=["English guide, works offline", "Hindi guide pages", "Help link on each screen", "A printable front-desk guide"]),
    dict(type="cta", heading="Tick every <span class='hl'>box</span>", q="What is on your list?", hq="आपकी सूची में और क्या है? बताइए।", save="Comment GETXTRA", small=SMALL)]),
  # 8 fb-bhakti-bhavna: calm, people-first, for staff and member families (Hindi-first)
  dict(account="fb-bhakti-bhavna", feature="Gentle care for members and staff",
       caption="Fewer nagging messages, clearer accounts, an easier first day.\nसदस्यों और स्टाफ़ का ख़याल।\n\nSmall choices in the software that keep members and staff at ease.\nSwipe →",
       slides=[
    dict(type="hero", label="परिवार", heading="सदस्य भी अपने, स्टाफ़ भी अपना।", tagline="हर दिन, थोड़ा सुकून।"),
    dict(type="point", label="01 · सदस्य", heading="बेवजह के रिमाइंडर नहीं।", body="While auto-renewal is on, no renewal reminders go out; inactive members get no dues reminders.", pill="कम संदेश"),
    dict(type="point", label="02 · सदस्य", heading="पहली बार ऐप, बिना दबाव।", body="The member app asks four first-run questions, and each one is optional.", pill="सब वैकल्पिक"),
    dict(type="point", label="03 · सदस्य", heading="अपग्रेड का हिसाब, साफ़ साफ़।", body="The app shows what each other plan costs now; the member pays only the difference.", pill="सिर्फ़ फ़र्क़ का पैसा"),
    dict(type="point", label="04 · स्टाफ़", heading="पूरी गाइड, हिंदी में भी।", body="Hindi guide pages cover the install, the first day, the door, payments, the apps and the FAQ.", pill="अपनी भाषा में"),
    dict(type="point", label="05 · स्टाफ़", heading="हिसाब में कोई उलझन नहीं।", body="Two credit notes on one paid invoice no longer give the member's advance back twice.", pill="सही हिसाब"),
    dict(type="cta", heading="सेवा में <span class='hl'>सुकून</span>", q="Who in your gym would this help?", hq="अपने जिम की टीम के साथ शेयर कीजिए।", save="Comment GETXTRA", small=SMALL)]),
]
