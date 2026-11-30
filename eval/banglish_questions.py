"""
BANGLISH add-on set (added 30 Nov 2026): 36 law questions written in Bangla with Latin letters, the way many users
type. Each one is a hand-written Banglish version of an existing Bangla-script question of the frozen test set
(eval/data/test.jsonl, type "generated", 4 per area, picked by a fixed hash), with the SAME meaning, so it keeps
that question's gold sections and reference answer and can be compared one to one with it.
style: "phonetic" = only Bangla words in Latin letters; "code_mixed" = with the English words people mix in.
Used by make_banglish.py.
"""
BANGLISH = [
    # (source question id in test.jsonl, Banglish question, style)
    ("q-95448ca65791", "rajshahi shohore rastay keu amake oshalin montobbo kore ba shorir sporsho kore uttokto korle tar ki shasti hobe?", "phonetic"),
    ("q-33d16d961870", "churir mamlar bichar cholar shomoy jodi dekha jay asami asole criminal breach of trust korse ba churi kora mal nise, taile ki take oi oporadhe shaja deya jabe?", "code_mixed"),
    ("q-4d192c880226", "dhaka metro te ami police na hoyeo jodi police er uniform ba oirokom dekhte poshak pori, taile aine ki hobe?", "code_mixed"),
    ("q-cfeb21ff9664", "court jodi charge frame na korei rai ar dondo dey, taile ki oi dondo batil hoye jay?", "code_mixed"),
    ("q-6a8473ba2c70", "songrokkhito mohila asoner nirbachone shesh khali asoner jonno duijon prarthir votemaan soman hoile ar hostantor korar moto uddritto na thakle ke jitben?", "phonetic"),
    ("q-9ff8f82316c2", "ami jodi ekta baccha ke rastay vikkha koriye nei, taile aine amar ki shasti hobe?", "phonetic"),
    ("q-a7af5c7c79aa", "amar chele ke ekta oporadher jonno dhorse, oi case kothay shunani hobe? amra dhakar dokkhin dike thaki.", "code_mixed"),
    ("q-a606b3369835", "ami amar 16 bochorer meyer biye dite chai karon she pregnant, eta ki legal hobe?", "code_mixed"),
    ("q-df17283c7ce6", "hindu bidhoba hisebe shamir mrittur por ami abar biye korsi. ekhon ki amar bacchader obhibhabok onno kauke niyog kora jay?", "phonetic"),
    ("q-659fb9045b20", "ami amar nabalok choto bhai er dekhashona kortesi. ami ki tar obhibhabok niyog er jonno adalote abedon korte pari?", "phonetic"),
    ("q-ef8b5d59e771", "divorce act 1869 onujayi divorce er abedone court ki ki bishoy check kore?", "code_mixed"),
    ("q-9b7f04a260d9", "christian biyer registration e kono vul dhora porle registrar kivabe ta thik koren?", "code_mixed"),
    ("q-d4eddc525a11", "ami ekta shromik union banate chai, ki ki document joma dite hobe?", "code_mixed"),
    ("q-66db38c54d9b", "ami chakri charsi kintu shesh beton ar bokeya pai nai. ekhon kivabe dabi korbo?", "phonetic"),
    ("q-285c08b2cca7", "EPZ te kaj kori, maternity leave nitesi. amar prosuti kollyan subidhar taka kivabe hishab kora hobe?", "code_mixed"),
    ("q-20905b2634c4", "trade union ke protibochor kokhon report joma dite hoy?", "code_mixed"),
    ("q-26db520f2a90", "ami ekta nibondhito society r pokkhe podadhikar bole mamla kortesi. ami mara gele ba pod chere dile ki mamla ta batil hoye jabe?", "phonetic"),
    ("q-ae0878ee3112", "amar bhai tour operator chilen, ekhon uni mara gesen. ami ki tar registration certificate ta nijer name e korte parbo?", "code_mixed"),
    ("q-e719926b6007", "ami cha ba coffee chash ar utpadoner jonno jomi rakhi. ami ki jomir sorbochcho shimar beshi jomi rakhte parbo?", "phonetic"),
    ("q-fdfa59848ba0", "amar bacchar jonmo nibondhon er shomoy vul tottho diye felsi, ki hobe?", "phonetic"),
    ("q-1c2c26e8031c", "ami ekjon choto dokandar, amar bochore income 4 lakh taka. amake ki turnover tax dite hobe? koto dite hobe?", "code_mixed"),
    ("q-e802dc805d4b", "dhakay developer er kach theke flat kinle dolil registration er shomoy income tax aine ki tax dite hoy?", "code_mixed"),
    ("q-a42a7954c146", "kono company jodi source tax na kete chukti onujayi amake puro 50,000 taka (tax charai payment) dey, taile source tax kon amount er upor hishab hobe?", "code_mixed"),
    ("q-d7c8ee23433b", "ekta tax notice amar bashay pouchay nai, kintu amar thikanay dak e pathano hoise - ki korbo?", "phonetic"),
    ("q-9f63c2cc8a32", "khulna krishi bishshobiddaloy er kono kortripokkher shobhar korum kivabe thik hoy?", "phonetic"),
    ("q-753b57f88c95", "dhaka university te postgraduate porar jonno ki kono board thake?", "code_mixed"),
    ("q-e44788309621", "sorkari prathomik biddaloy shikkhok kollyan trust aine shikkhoker 'poshyo' bolte kader bujhay?", "phonetic"),
    ("q-a412351b585a", "islamic arabic university r kono member er pod khali hoye gele ke notun member niyog diben ar oi notun member er meyad koto din hobe?", "code_mixed"),
    ("q-cf9b91b110e3", "succession act 1925 onujayi biyer age boidho chuktite kono stri shamir shompottir ongsho na neyar kotha mene nile, shami will chara mara gele ki uni ongsho paben?", "code_mixed"),
    ("q-396c23558862", "city corporation er kono sheba niye obhijog thakle tar process kothay jana jabe?", "code_mixed"),
    ("q-ac94a38886ae", "ami ekta company r shareholder, ami ki tader annual account ar balance sheet dekhte parbo?", "code_mixed"),
    ("q-97ad887e5411", "ayodin jukto lobon er karkhanay sorkari kormokorta ki porowana chara dhuke tollashi korte paren?", "phonetic"),
    ("q-8287149fab65", "md sajedul haque manik bonam rashtro mamlay asami kon juktite mamla ta druto bichar tribunal theke ferot pathanor abedon korechilen?", "phonetic"),
    ("q-b2435167e8e5", "baynapotro er vittite chukti specific performance er mamlay badi ke ki ki proman korte hoy?", "code_mixed"),
    ("q-e527bb19ca5f", "university ki porikkhay unfair means er obhijoge chatroder shasti deyar age tader protibad er shujog dite badhyo?", "code_mixed"),
    ("q-3458e0673423", "sthayi nishedhaggar mamlay adalot ke ki badir dokhol er boidhota jachai korte hoy?", "phonetic"),
]
