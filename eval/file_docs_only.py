"""
Content of the FILE-ONLY benchmark (added 30 Nov 2026): 12 fictional Bangladeshi documents (6 English, 6 Bangla)
in which the person's legal question is written INSIDE the file. The user types nothing, so the app sends its fixed
prompt (frontend/components/Chat.tsx FILE_ONLY_PROMPT) with the file. Used by make_files_only.py.
All names, numbers and places are invented. Every reference answer is taken only from the gold sections listed.
Reference answers are in English because the prompt the app sends is English (the answer language follows the
user's message); the file language is kept in `lang`.
"""
BLA = "বাংলাদেশ-শ্রম-আইন-২০০৬-2006-s"
PC = "the-penal-code-1860-1860-s"
MF = "the-muslim-family-laws-ordinance-1961-1961-s"
NI = "the-negotiable-instruments-act-1881-1881-s"
IT = "আয়কর-আইন-২০২৩-2023-s"
SAT = "the-state-acquisition-and-tenancy-act-1950-east-bengal-act-1951-s"
CA = "শিশু-আইন-২০১৩-2013-s"
HM = "হিন্দু-বিবাহ-নিবন্ধন-আইন-২০১২-2012-s"
LO = "ভূমি-অপরাধ-প্রতিরোধ-ও-প্রতিকার-আইন-২০২৩-2023-s"

# text format: "docx" or "pdf" (text layer). Every doc is also made as a scanned PDF and a phone photo.
# Each doc has ONE question (the one written in it): (file_question, gold_chunk_ids, reference_answer).
DOCS_ONLY = [
    {"doc": "fo01-resignation", "lang": "en", "text_format": "docx", "domain": "labour",
     "title": "Letter to the Legal Aid Desk",
     "body": """Mirpur Section 10, Dhaka
Date: 18 October 2026

To: Legal Aid Desk, Workers' Rights Centre

Dear Sir/Madam,

I am Mst. Hasina Begum, a permanent Quality Inspector at Lalbagh Apparels Ltd. I joined on 1 March 2019,
so I have worked there for 7 full years without a break. My monthly wage is Tk 16,500.

I have been offered a better job in Narayanganj and I want to resign. My supervisor says I must give
"3 months notice" or lose all my dues, and that I get nothing extra because I am the one leaving.

My questions:
1. How much notice do I have to give, and what happens if I cannot work the whole notice period?
2. Will I get any money for my 7 years of service if I resign?

Thank you.
Hasina Begum
Card No. LA-2210""",
     "question": ("How much notice must a permanent worker give to resign, and does a worker with 7 years of service "
                  "get any money on resignation?",
                  BLA + "২৭-p1;" + BLA + "২৭-p2",
                  "The letter is from a permanent worker with 7 continuous years of service who wants to resign. Under "
                  "section 27 of the Bangladesh Labour Act, 2006 a permanent worker may resign by giving the employer 60 "
                  "days' written notice (not 3 months). If she wants to leave without serving the notice, she may pay the "
                  "employer wages equal to the notice period instead. Because she has served 5 years or more but less "
                  "than 10 years, the employer must pay her compensation of 14 days' wages for every completed year of "
                  "service (7 x 14 = 98 days' wages), or gratuity if payable, whichever is higher, in addition to her "
                  "other benefits under the Act. So she does not lose her dues by resigning.")},

    {"doc": "fo02-shop-cash", "lang": "en", "text_format": "pdf", "domain": "criminal",
     "title": "Note about our cashier",
     "body": """Shapla Electronics, Shop 42, Station Road, Mymensingh
Written on 9 November 2026 by the owner, Md. Abdul Mannan

Mr. Rakib Hasan has worked in my shop as a salaried cashier since 2024. Every evening he keeps the
day's sales in the cash box and deposits them in the bank the next morning. That is his job.

On 3 November 2026 he did not deposit Tk 85,000 from the previous day's sales. The bank slip he gave me
was fake. Since then he has not come to work and his phone is off. Two other staff saw him take the
money from the cash box.

My question: Rakib did not break in or steal from outside; I trusted him with the money.
What crime is this under the law, and what punishment can he get?""",
     "question": ("What offence does a salaried cashier commit by keeping the shop's cash he was trusted with, and what is "
                  "the punishment?",
                  PC + "405-p1;" + PC + "408",
                  "The note says a salaried cashier who was entrusted with the day's sales kept Tk 85,000 instead of "
                  "depositing it. Dishonestly misappropriating property one has been entrusted with is 'criminal breach "
                  "of trust' (section 405 of the Penal Code, 1860). Because he did it as a clerk or servant entrusted "
                  "with the property in that capacity, section 408 applies: imprisonment of either description for up "
                  "to seven years, and he is also liable to a fine.")},

    {"doc": "fo03-second-marriage", "lang": "en", "text_format": "pdf", "domain": "family",
     "title": "Letter to a family lawyer",
     "body": """Sylhet, 25 October 2026

Dear Advocate,

My name is Farzana Yasmin. I married Mr. Tanvir Ahmed in 2017 under Muslim law; our dower (mohrana) is
Tk 5,00,000, of which Tk 1,00,000 was paid at the wedding. We have two daughters.

My husband now says he will marry another woman next month. He has not asked me, and I will not agree.
He says a Muslim man can marry again whenever he wants and nobody can stop him.

Please tell me:
- Does he need anyone's permission to marry again while I am his wife?
- If he marries without that permission, what happens to him, and what about my unpaid dower?

Farzana Yasmin
Zindabazar, Sylhet""",
     "question": ("Does a Muslim husband need permission to marry again during an existing marriage, and what are the "
                  "consequences if he does it without permission, including for the unpaid dower?",
                  MF + "6-p2;" + MF + "6-p3",
                  "Under section 6 of the Muslim Family Laws Ordinance, 1961 no man may contract another marriage "
                  "during an existing marriage without the previous written permission of the Arbitration Council, and "
                  "a marriage without that permission must not be registered. He has to apply to the Chairman with the "
                  "reasons and say whether the existing wife consents; the Council (with a representative of each "
                  "side) grants permission only if the marriage is necessary and just. If he marries without "
                  "permission he must immediately pay the entire dower, prompt and deferred, due to the existing wife "
                  "(here the unpaid Tk 4,00,000), which is recoverable as arrears of land revenue, and on conviction "
                  "upon complaint he can be punished with simple imprisonment up to one year, or a fine up to "
                  "Tk 10,000, or both.")},

    {"doc": "fo04-cheque", "lang": "en", "text_format": "docx", "domain": "uncategorized",
     "title": "CHEQUE RETURN MEMO",
     "body": """Padma Commercial Bank PLC, Khulna Branch                     Date: 12 November 2026

Cheque No.: PCB 4471209          Dated: 20 October 2026
Drawer: M/s Rahman Traders (A/C 0021-445-118)
Payee: Mr. Sohel Rana
Amount: Tk 3,50,000 (Three lakh fifty thousand only)

Reason for return: INSUFFICIENT FUNDS

-----------------------------------------------------------------
Handwritten on the back by Sohel Rana:
Mr. Rahman gave me this cheque for rice I supplied. The bank returned it today.
What can I do now under the law? Is there a deadline, and can he be punished?""",
     "question": ("A cheque was returned for insufficient funds; what can the payee do under the law, what are the "
                  "deadlines, and can the drawer be punished?",
                  NI + "138-p1;" + NI + "138-p2;" + NI + "141",
                  "The cheque (dated 20 October 2026) was presented within six months and returned for insufficient "
                  "funds, so section 138 of the Negotiable Instruments Act, 1881 can apply. The payee must send the "
                  "drawer a written demand for the money within 30 days of receiving the bank's information about the "
                  "return (by hand, by registered post with acknowledgement due, or by publication in a widely "
                  "circulated Bangla daily). If the drawer does not pay within 30 days of receiving the notice, he "
                  "commits an offence punishable with imprisonment up to one year, or a fine up to three times the "
                  "cheque amount, or both; from a fine, up to the cheque amount is paid to the holder. Under section "
                  "141 the court acts only on a written complaint by the payee, made within one month after that "
                  "30-day payment period ends, and it is tried by a Court of Sessions. He may also claim any unpaid "
                  "amount through a civil court.")},

    {"doc": "fo05-trade-licence", "lang": "en", "text_format": "pdf", "domain": "tax",
     "title": "Message from the trade licence office",
     "body": """Rajshahi City Corporation, Zone 3 Office
To: Mr. Nazmul Haque, proprietor, Haque Pharmacy, Shaheb Bazar
Date: 2 November 2026

Your application to renew your trade licence for 2026-27 cannot be processed. Please submit
proof of return submission (PSR) for income tax together with the application.

-----------------------------------------------------------------
My note (Nazmul Haque):
I have a TIN but I have never filed an income tax return. Is it really the law that I need
this proof to renew my trade licence? What counts as "proof of return submission"?""",
     "question": ("Is proof of return submission legally required to renew a trade licence in a city corporation, and "
                  "what counts as such proof?",
                  IT + "২৬৪-p1;" + IT + "২৬৪-p5",
                  "Yes. Under section 264 of the Income Tax Act, 2023 a person must submit proof of return submission "
                  "in the listed cases, and item 4 of sub-section (3) is obtaining and renewing a trade licence in a "
                  "city corporation or pourashava area. Proof of return submission means an acknowledgement receipt "
                  "or certificate of return filing, a system-generated certificate showing the taxpayer's name, TIN "
                  "and tax year, or a certificate with those details issued by the Deputy Commissioner of Taxes. The "
                  "officer responsible must not approve or renew the licence without it (section 264(5)). Having a "
                  "TIN alone is not enough: he has to file a return and show its proof.")},

    {"doc": "fo06-preemption", "lang": "en", "text_format": "docx", "domain": "land",
     "title": "Letter about my uncle's land share",
     "body": """Village Charpara, Upazila Kaharole, Dinajpur
Date: 14 November 2026

To whom it may concern,

My grandfather owned 3 bighas of paddy land (a raiyati holding). After his death it passed by
inheritance to my father and my uncle, Mr. Golam Mostafa. My father has died and I, Md. Jahid Hasan,
now hold his share by inheritance.

On 28 October 2026 my uncle sold his 1.5 bighas to Mr. Kamrul Islam of another village, who has no
share in this land. The sale deed was registered for Tk 9,00,000. I learned about the sale on
5 November 2026; I never got any notice.

Can I get this share sold to me instead of the outsider? By when must I apply, and what money
must I deposit?

Md. Jahid Hasan""",
     "question": ("Can a co-sharer by inheritance claim (pre-empt) a share of agricultural land sold to an outsider, by "
                  "when must he apply, and what must he deposit?",
                  SAT + "96-p1;" + SAT + "96-p2",
                  "Yes, this is pre-emption under section 96 of the State Acquisition and Tenancy Act, 1950. A share of "
                  "a raiyat's holding was sold to someone who is not a co-sharer, and he is a co-sharer tenant by "
                  "inheritance, so he can apply to the court for the share to be sold to him. Since no notice under "
                  "section 89 was served, he must apply within two months of the date he learned of the sale (here "
                  "from 5 November 2026), and never later than three years from the registration of the sale deed. "
                  "With the application he must deposit the price stated in the deed (Tk 9,00,000), compensation of "
                  "25% of that amount, and 8% simple annual interest on the price from the date of the sale deed to "
                  "the date of filing; otherwise the application is dismissed. All other co-sharers by inheritance and "
                  "the buyer must be made parties. (The section does not apply to homestead land; this is paddy land.)")},

    {"doc": "fo07-late-wages", "lang": "bn", "text_format": "pdf", "domain": "labour",
     "title": "শ্রমিকদের পক্ষ থেকে লেখা",
     "body": """তারিখ: ১৫ নভেম্বর ২০২৬
প্রতিষ্ঠান: মেসার্স সোনালী প্যাকেজিং লিমিটেড, আশুলিয়া, সাভার

আমরা এই কারখানার ৬০ জন স্থায়ী শ্রমিক। আমাদের মজুরি মাসিক ভিত্তিতে হয়। কিন্তু মালিক পক্ষ প্রতি মাসের
বেতন পরের মাসের ২৫ তারিখে দেয়। যেমন অক্টোবর মাসের বেতন এখনো পাইনি, বলা হয়েছে ২৫ নভেম্বর দেবে।
কখনো কখনো শুক্রবার ছুটির দিনে ডেকে বেতন দেয়।

আমাদের সহকর্মী জনাব আলমগীর হোসেন ৩১ অক্টোবর চাকরি ছেড়েছেন; তাকে বলা হয়েছে তার পাওনা
তিন মাস পরে দেওয়া হবে।

আমাদের প্রশ্ন: আইন অনুযায়ী মাসের বেতন কত দিনের মধ্যে দিতে হয়? আর চাকরি ছেড়ে দেওয়া
শ্রমিকের পাওনা কত দিনের মধ্যে দিতে হয়?

শ্রমিকদের পক্ষে
মোঃ শাহাদত হোসেন""",
     "question": ("আইন অনুযায়ী মাসের মজুরি কত দিনের মধ্যে দিতে হয়, আর চাকরি ছেড়ে দেওয়া শ্রমিকের পাওনা কত দিনের "
                  "মধ্যে দিতে হয়?",
                  BLA + "১২৩",
                  "No, paying October wages on 25 November is late. Under section 123 of the Bangladesh Labour Act, "
                  "2006 wages must be paid within seven working days after the end of the wage period, so a month's "
                  "wages must be paid within the first seven working days of the next month. All wages must be paid "
                  "on a working day (not on the Friday holiday). When a worker's employment ends for any reason, "
                  "including when the worker ends it himself, all wages due must be paid within thirty working days of "
                  "the date the employment ended; three months later is not allowed.")},

    {"doc": "fo08-child-arrest", "lang": "bn", "text_format": "docx", "domain": "children_women",
     "title": "একজন মায়ের আবেদন",
     "body": """তারিখ: ২০ নভেম্বর ২০২৬
ঠিকানা: বাসা ১২, রোড ৪, খালিশপুর, খুলনা

আমি মোসাঃ রোকেয়া খাতুন। আমার ছেলে সাকিব হোসেনের বয়স ১৩ বছর; সে সপ্তম শ্রেণিতে পড়ে।
তার জন্ম নিবন্ধন সনদ আমার কাছে আছে।

গত ১৮ নভেম্বর পাড়ার একটি মারামারির ঘটনায় পুলিশ তাকে ধরে নিয়ে যায়। থানায় নেওয়ার সময়
তার হাতে হাতকড়া পরানো ছিল। সে সারা রাত বড়দের সাথে একই হাজতে ছিল। পুলিশ তার বয়স
জিজ্ঞেস করেনি, আর আমাকে কেউ কিছু জানায়নি; আমি পরদিন প্রতিবেশীর কাছে শুনেছি।

আমার প্রশ্ন: একটি শিশুকে গ্রেফতারের পর পুলিশ কি এভাবে হাতকড়া দিতে পারে এবং বড়দের সাথে
রাখতে পারে? পুলিশের কী কী করার কথা ছিল?

রোকেয়া খাতুন""",
     "question": ("গ্রেফতারের পর পুলিশ কি একটি শিশুকে হাতকড়া দিতে এবং বড়দের সাথে রাখতে পারে? পুলিশের কী করার কথা "
                  "ছিল?",
                  CA + "৪৪;" + CA + "৪৫",
                  "No. Under the Children Act, 2013 a 13-year-old is a child. Section 44 says that after arresting a "
                  "child the police may not put handcuffs or a rope around the waist on the child. The arresting "
                  "officer must immediately inform the Child Affairs Police Officer of the reason, place and "
                  "allegation, and must determine and record the child's age, checking the birth registration "
                  "certificate (or school certificate). If the police station has no safe place suitable for a child, "
                  "the child must be kept in a safe place until produced in court, and must not be kept together with "
                  "adults or convicted children or offenders. Under section 45 the Child Affairs Police Officer must "
                  "inform the child's parents (or guardian), the probation officer and, if needed, the nearest Board "
                  "about the arrest.")},

    {"doc": "fo09-hindu-marriage", "lang": "bn", "text_format": "pdf", "domain": "family",
     "title": "প্রশ্ন: আমাদের বিয়ে কি বৈধ?",
     "body": """তারিখ: ৬ নভেম্বর ২০২৬
নাম: শ্রীমতী দীপা রানী সাহা
ঠিকানা: গ্রাম পাঁচথুপি, উপজেলা বোয়ালমারী, ফরিদপুর

২০১৫ সালে হিন্দু শাস্ত্র মতে পুরোহিত দিয়ে, সাতপাক ও সিঁদুরদান করে শ্রী বিপ্লব কুমার সাহার সাথে
আমার বিয়ে হয়। তখন বিয়ের কোনো নিবন্ধন করা হয়নি।

এখন আমার শ্বশুরবাড়ির কয়েকজন বলছেন যে নিবন্ধন না থাকায় আমাদের বিয়ে আইনের চোখে বৈধ নয়।

আমার প্রশ্ন:
১. নিবন্ধন না হওয়ায় কি আমাদের বিয়ে অবৈধ?
২. এত বছর পরে এখন কি আমরা বিয়ে নিবন্ধন করতে পারি?

দীপা রানী সাহা""",
     "question": ("নিবন্ধন না হওয়ায় কি হিন্দু শাস্ত্র মতে হওয়া বিয়ে অবৈধ? এত বছর পরে কি বিয়ে নিবন্ধন করা যায়?",
                  HM + "৩;" + HM + "৬",
                  "No, the marriage is not invalid. Under section 3 of the Hindu Marriage Registration Act, 2012 a "
                  "Hindu marriage may be registered, in the prescribed manner, to secure documentary proof of it; "
                  "registration is not compulsory, and a marriage performed according to Hindu shastra is not made "
                  "invalid because it was not registered under the Act. Yes, it can still be registered: under "
                  "section 6 the Hindu Marriage Registrar registers a marriage on the application of either party, "
                  "and a marriage performed before the Act came into force can also be registered on such an "
                  "application.")},

    {"doc": "fo10-late-return", "lang": "bn", "text_format": "docx", "domain": "tax",
     "title": "আয়কর রিটার্ন নিয়ে প্রশ্ন",
     "body": """তারিখ: ২২ নভেম্বর ২০২৬
নাম: জনাব মাহমুদুল হাসান, টিআইএন: ৪৪৭১২৯০৩৮৮১৫
পেশা: বেসরকারি চাকরি, মিরপুর, ঢাকা

আমার আয় করযোগ্য, তাই রিটার্ন দাখিল করা আমার জন্য বাধ্যতামূলক। এ বছর অসুস্থতা ছাড়াই শুধু ভুলে যাওয়ার
কারণে আমি করদিবসের মধ্যে রিটার্ন দাখিল করতে পারিনি। আগে কখনো আমার কর নির্ধারণ হয়নি;
এটাই আমার প্রথম রিটার্ন।

আমার বেতন থেকে অফিস কিছু উৎসে কর কেটেছে, কিন্তু মোট করের চেয়ে তা কম।

আমার প্রশ্ন:
১. দেরিতে রিটার্ন দিলে আমার কত জরিমানা হতে পারে?
২. দেরির জন্য কি আমাকে বাড়তি কর দিতে হবে?

মাহমুদুল হাসান""",
     "question": ("প্রথমবারের করদাতা করদিবসের মধ্যে রিটার্ন না দিলে কত জরিমানা হতে পারে, আর দেরির জন্য কি বাড়তি কর "
                  "দিতে হয়?",
                  IT + "২৬৬-p1;" + IT + "১৭৪",
                  "Under section 266(1) of the Income Tax Act, 2023, if a person fails without reasonable cause to "
                  "file a return, the Deputy Commissioner of Taxes may impose a penalty of 10% of the tax on the last "
                  "assessed income, at least Tk 1,000, plus Tk 50 for every day the failure continues; but for an "
                  "individual taxpayer who has never been assessed before, like him, the penalty cannot exceed "
                  "Tk 5,000. Forgetting is not a reasonable cause. In addition, under section 174 a taxpayer who files "
                  "after the tax day pays extra tax: total tax = A + (A - B) x months x 0.02, where A is the tax he "
                  "would have paid on time and B is the advance tax and tax deducted at source already paid; that is "
                  "2% per month (a part of a month counts as a full month, at most 24 months) on the tax not already "
                  "covered by the deductions.")},

    {"doc": "fo11-land-grab", "lang": "bn", "text_format": "pdf", "domain": "land",
     "title": "জমি দখল নিয়ে লিখিত বিবরণ",
     "body": """তারিখ: ১০ নভেম্বর ২০২৬
নাম: মোঃ আনোয়ার হোসেন
গ্রাম: চরকাউয়া, উপজেলা ও জেলা: বরিশাল

খতিয়ান নং ২১৭, দাগ নং ৪৪৫-এর ৩৩ শতাংশ জমি আমি ২০১৯ সালে রেজিস্ট্রিকৃত দলিলে কিনেছি এবং
নামজারি করে হালনাগাদ খতিয়ান আমার নামে আছে। জমিতে আমি নিজে ধান চাষ করে আসছি।

গত ২ নভেম্বর প্রতিবেশী জনাব সেলিম মিয়া লোকজন নিয়ে আমার জমিতে বেড়া দিয়ে দখল করে নিয়েছেন। কোনো
আদালতের আদেশ নেই। আমাকে জমিতে ঢুকতে দেওয়া হচ্ছে না। এ বিষয়ে কোনো দেওয়ানি মামলা চলছে না।

আমার প্রশ্ন: আদালতের আদেশ ছাড়া এভাবে দখল করা কি অপরাধ? দখল ফিরে পেতে আমি কোথায় আবেদন করব
এবং কত দিনের মধ্যে নিষ্পত্তি হওয়ার কথা?

আনোয়ার হোসেন""",
     "question": ("আদালতের আদেশ ছাড়া কাউকে তার জমি থেকে দখলচ্যুত করা কি অপরাধ? দখল ফিরে পেতে কোথায় আবেদন করতে "
                  "হয় এবং কত দিনের মধ্যে নিষ্পত্তি হওয়ার কথা?",
                  LO + "৭;" + LO + "৮-p1",
                  "Yes. Under section 7 of the Land Offences Prevention and Remedy Act, 2023, a person who lawfully "
                  "holds possession (here the owner by registered deed with the updated khatian in his name) may not "
                  "be evicted or dispossessed, or prevented from entering the land, without an order of a competent "
                  "court or authority; doing so is an offence punishable with imprisonment up to two years and a "
                  "fine. Under section 8 he can apply to the Executive Magistrate of the area to get possession back. "
                  "The magistrate hears both sides and holds a local inquiry, and if satisfied that he was "
                  "dispossessed without lawful process, orders his possession restored. The application must be "
                  "disposed of, and where applicable possession restored, within three months of receiving it. This "
                  "route is not available if a civil suit on the same matter is pending (here none is).")},

    {"doc": "fo12-leaflet", "lang": "bn", "text_format": "docx", "domain": "criminal",
     "title": "বাজারে বিলি করা লিফলেট ও আমার প্রশ্ন",
     "body": """লিফলেটের লেখা (ছাপানো, ১২ নভেম্বর ২০২৬ কালীগঞ্জ বাজারে বিলি করা হয়েছে):
"সাবধান! মুদি দোকানদার মোঃ ইকবাল হোসেন একজন চোর ও প্রতারক। তার দোকান থেকে কেউ কিছু কিনবেন না।"

--------------------------------------------------
আমার লেখা (মোঃ ইকবাল হোসেন, কালীগঞ্জ, ঝিনাইদহ):
আমি কখনো চুরি বা প্রতারণা করিনি; আমার বিরুদ্ধে কোনো মামলাও নেই। পাশের দোকানের জনাব বাবুল
আক্তার ব্যবসায়িক শত্রুতা থেকে এই লিফলেট ছাপিয়ে বিলি করেছেন; দুজন সাক্ষী তাকে বিলি করতে দেখেছেন।
এরপর থেকে আমার বিক্রি অর্ধেক হয়ে গেছে, লোকজন আমাকে চোর বলে ডাকে।

আমার প্রশ্ন: এটা কি আইনে অপরাধ? এর শাস্তি কী?""",
     "question": ("কাউকে মিথ্যাভাবে চোর ও প্রতারক বলে লিফলেট ছাপিয়ে বিলি করা কি অপরাধ? এর শাস্তি কী?",
                  PC + "499-p1;" + PC + "500",
                  "Yes, this can be defamation. Under section 499 of the Penal Code, 1860, whoever by words intended to "
                  "be read (such as a printed leaflet) makes or publishes an imputation about a person, intending to "
                  "harm, or knowing or having reason to believe it will harm, that person's reputation, defames him, "
                  "unless one of the exceptions applies. Calling him a thief and a cheat in a leaflet distributed in "
                  "the market is such an imputation. Under section 500 the punishment for defamation is simple "
                  "imprisonment for up to two years, or a fine, or both.")},
]
