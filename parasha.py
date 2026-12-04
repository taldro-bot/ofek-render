"""21.11 Tal: weekly Torah portion in 2 minutes, male Soniox voice, typewriter video.
  python parasha.py new  -> (Wednesday) looks up next Shabbat's parasha (Hebcal), creates job r<YYMMDD>650 (kind diary,
                            typewriter) + appends to state/pending.txt. dub.yml renders it with typewriter.py.
Friday 07:00 the site engine (parashaMail_) mails Tal the video with download / WhatsApp / Facebook buttons."""
import json, datetime, urllib.request, os, sys

# original short summaries (Tal's channel voice). Key = parasha name as Hebcal writes it in Hebrew, without "פרשת".
P = {
 'וישלח': [
  'שבת שלום חברים, כאן טל מאופק את טל מנופים, ופרשת השבוע בשתי דקות: פרשת וישלח.',
  'יעקב חוזר הביתה אחרי עשרים שנה אצל לבן, ושומע שעשיו אחיו יוצא לקראתו עם ארבע מאות איש.',
  'הוא מתכונן בשלוש דרכים: שולח מתנות גדולות, מתפלל, ומחלק את המחנה לשניים, שאם יפגע אחד, השני יינצל.',
  'בלילה יעקב נשאר לבד, ונאבק עם איש עד עלות השחר. הוא לא מוותר, ומקבל שם חדש: ישראל.',
  'בבוקר, במקום מלחמה, האחים נפגשים, מתחבקים ובוכים. עשיו חוזר לשעיר ויעקב ממשיך בדרכו.',
  'בהמשך הפרשה יש גם רגעים קשים: המעשה בדינה בשכם, ופטירתה של רחל בדרך, בלידת בנימין.',
  'הפרשה מסתיימת ברשימת צאצאי עשיו, ומלכי אדום.',
  'מה לוקחים לשבוע? כמו יעקב: להתכונן טוב, לא לוותר באמצע, ולפעמים הפגישה הכי מפחידה נגמרת בחיבוק.',
  'שבת שלום ומבורכת מכל הצוות של אופק את טל מנופים.'],
 'וישב': [
  'שבת שלום חברים, כאן טל מאופק את טל מנופים, ופרשת השבוע בשתי דקות: פרשת וישב.',
  'יעקב אוהב את יוסף יותר מכל בניו, ותופר לו כתונת פסים. האחים מקנאים, ויוסף עוד מספר להם על חלומות שבהם הם משתחווים לו.',
  'האחים זורקים את יוסף לבור, ובסוף מוכרים אותו לסוחרים שבדרך למצרים. ליעקב הם מביאים את הכתונת טבולה בדם.',
  'באמצע הפרשה יש את סיפור יהודה ותמר, שבסופו יהודה מודה בטעות שלו ואומר: צדקה ממני.',
  'במצרים יוסף מגיע לבית פוטיפר, מצליח בכל דבר, אבל בגלל עלילת שקר נזרק לבית הסוהר.',
  'גם שם הוא לא מתייאש. הוא פותר את החלומות של שר המשקים ושר האופים, ומבקש: תזכור אותי.',
  'והפסוק האחרון: ולא זכר שר המשקים את יוסף, וישכחהו.',
  'מה לוקחים לשבוע? גם כשנופלים לבור, לא מאבדים את האמונה. העבודה הטובה תמיד מחכה לרגע שלה.',
  'שבת שלום ומבורכת מכל הצוות של אופק את טל מנופים.'],
 'מקץ': [
  'שבת שלום חברים, כאן טל מאופק את טל מנופים, ופרשת השבוע בשתי דקות: פרשת מקץ.',
  'פרעה חולם שבע פרות שמנות ושבע רזות, ושבע שיבולים מלאות ושבע דקות. אף אחד לא יודע לפתור.',
  'ואז שר המשקים נזכר ביוסף. מוציאים אותו מהבור, והוא מסביר: שבע שנות שובע ואחריהן שבע שנות רעב.',
  'יוסף גם מציע תוכנית עבודה: לאגור תבואה בשנים הטובות. פרעה ממנה אותו למשנה למלך על כל מצרים.',
  'כשהרעב מגיע, אחי יוסף יורדים לקנות אוכל ולא מזהים אותו. יוסף מזהה אותם, ובודק אם הם השתנו.',
  'הוא מאשים אותם בריגול, משאיר את שמעון, ודורש שיביאו את בנימין הצעיר.',
  'בסוף הפרשה הגביע של יוסף נמצא באמתחת של בנימין, והמתח בשיא.',
  'הפרשה הזאת נקראת בדרך כלל בחנוכה. מה לוקחים? מי שמתכנן נכון בזמנים הטובים, מחזיק מעמד בזמנים הקשים.',
  'שבת שלום וחנוכה שמח מכל הצוות של אופק את טל מנופים.'],
 'ויגש': [
  'שבת שלום חברים, כאן טל מאופק את טל מנופים, ופרשת השבוע בשתי דקות: פרשת ויגש.',
  'יהודה ניגש אל יוסף, ומציע את עצמו לעבד במקום בנימין. הוא לא מוכן לחזור לאבא בלי הילד.',
  'יוסף כבר לא יכול להתאפק. הוא מוציא את כולם מהחדר ואומר לאחיו: אני יוסף. העוד אבי חי?',
  'האחים בהלם ומפחדים, אבל יוסף מרגיע: אל תיעצבו, לא אתם שלחתם אותי הנה, אלא האלוקים, כדי להחיות אנשים.',
  'יעקב שומע שיוסף חי, ולא מאמין. רק כשהוא רואה את העגלות ששלח יוסף, ותחי רוח יעקב אביהם.',
  'כל המשפחה, שבעים נפש, יורדת למצרים. יוסף ויעקב נפגשים אחרי עשרים ושתיים שנה, בבכי ארוך.',
  'המשפחה מתיישבת בארץ גושן, ויוסף מנהל את מצרים בשנות הרעב.',
  'מה לוקחים לשבוע? לקחת אחריות כמו יהודה, ולסלוח כמו יוסף. ככה בונים משפחה, וגם עסק.',
  'שבת שלום ומבורכת מכל הצוות של אופק את טל מנופים.'],
 'ויחי': [
  'שבת שלום חברים, כאן טל מאופק את טל מנופים, ופרשת השבוע בשתי דקות: פרשת ויחי.',
  'יעקב חי במצרים שבע עשרה שנה, וכשמתקרב סופו, הוא מבקש מיוסף להישבע שיקבור אותו בארץ ישראל.',
  'הוא מברך את בני יוסף, אפרים ומנשה, ושם את הצעיר לפני הבכור. מכאן הברכה שמברכים את הילדים בכל ליל שבת: ישימך אלוקים כאפרים וכמנשה.',
  'אחר כך יעקב אוסף את כל שנים עשר בניו, ונותן לכל אחד ברכה שמתאימה בדיוק לאופי שלו.',
  'יעקב נפטר, ומסע גדול עולה מצרימה לקבור אותו במערת המכפלה בחברון.',
  'האחים חוששים שעכשיו יוסף ינקום בהם, אבל יוסף מרגיע ומבטיח לדאוג להם ולילדיהם.',
  'בסוף הפרשה גם יוסף נפטר, ומבקש: כשתצאו ממצרים, תעלו את עצמותיי איתכם. וכאן נגמר ספר בראשית.',
  'מה לוקחים לשבוע? לכל אחד יש כישרון משלו, והמשפחה חזקה כשכל אחד במקום הנכון. חזק חזק ונתחזק.',
  'שבת שלום ומבורכת מכל הצוות של אופק את טל מנופים.'],
 'שמות': [
  'שבת שלום חברים, כאן טל מאופק את טל מנופים, ופרשת השבוע בשתי דקות: פרשת שמות.',
  'קם מלך חדש במצרים, שלא מכיר את יוסף. הוא משעבד את בני ישראל בעבודת פרך, ומצווה להשליך כל בן שנולד ליאור.',
  'יוכבד מסתירה את משה שלושה חודשים, ואז שמה אותו בתיבה על היאור. בת פרעה מוצאת אותו ומגדלת אותו בארמון.',
  'משה גדל, רואה מצרי מכה עברי, ומתערב. הוא בורח למדיין, מתחתן עם ציפורה ורועה את הצאן של יתרו.',
  'במדבר הוא רואה סנה בוער באש, והסנה לא נשרף. שם אלוקים אומר לו: לך אל פרעה, והוצא את עמי ממצרים.',
  'משה מתנגד: מי אני? הם לא יאמינו לי, ואני כבד פה. אלוקים נותן לו אותות, ואת אהרן אחיו שידבר איתו.',
  'פרעה רק מכביד את העבודה: מעכשיו תאספו קש לבד. העם כועס, ומשה שואל: למה הרעות לעם הזה?',
  'מה לוקחים לשבוע? גם מי שמרגיש שהוא לא מתאים לתפקיד, יכול להוביל. וההתחלה הקשה היא לא סוף הסיפור.',
  'שבת שלום ומבורכת מכל הצוות של אופק את טל מנופים.'],
 'וארא': [
  'שבת שלום חברים, כאן טל מאופק את טל מנופים, ופרשת השבוע בשתי דקות: פרשת וארא.',
  'אלוקים מבטיח למשה ארבע לשונות של גאולה: והוצאתי, והצלתי, וגאלתי, ולקחתי. מכאן ארבע הכוסות בליל הסדר.',
  'משה ואהרן באים לפרעה. המטה של אהרן הופך לתנין, והחרטומים עושים אותו דבר, אבל המטה של אהרן בולע את המטות שלהם.',
  'מתחילות המכות: היאור הופך לדם, ואחר כך צפרדעים בכל מקום, בבתים, במיטות ובתנורים.',
  'אחר כך כינים, ערוב, דבר בבהמות, שחין, וברד עם אש בתוכו. החרטומים כבר אומרים: אצבע אלוקים היא.',
  'בכל פעם פרעה מבטיח לשחרר, וכשהמכה נגמרת הוא מתחרט. ויחזק לב פרעה.',
  'הפרשה מסתיימת אחרי מכת ברד, ופרעה עדיין לא משלח את העם.',
  'מה לוקחים לשבוע? לא לחכות למכה הבאה כדי לעשות את הדבר הנכון. מבטיחים? מקיימים.',
  'שבת שלום ומבורכת מכל הצוות של אופק את טל מנופים.'],
 'בא': [
  'שבת שלום חברים, כאן טל מאופק את טל מנופים, ופרשת השבוע בשתי דקות: פרשת בא.',
  'שלוש המכות האחרונות: ארבה שאוכל את כל מה שהברד השאיר, וחושך כל כך כבד שאי אפשר לזוז. ולכל בני ישראל היה אור במושבותם.',
  'כאן ניתנת המצווה הראשונה לעם: החודש הזה לכם ראש חודשים. מתחילים לספור זמן משלנו.',
  'כל משפחה לוקחת שה, שוחטת את קורבן הפסח, ושמה מהדם על המשקוף ועל המזוזות.',
  'בחצות הלילה מגיעה מכת בכורות. פרעה קם בלילה ואומר: קומו צאו מתוך עמי.',
  'בני ישראל יוצאים בחיפזון, הבצק לא מספיק להחמיץ, ומכאן המצה. יוצאים שש מאות אלף איש.',
  'הפרשה נגמרת במצוות לזכור את היציאה, לספר לילדים, ובמצוות תפילין.',
  'מה לוקחים לשבוע? חירות מתחילה בניהול הזמן שלך. וכשמגיע הרגע, יוצאים לדרך, גם בלי שהכל מושלם.',
  'שבת שלום ומבורכת מכל הצוות של אופק את טל מנופים.'],
 'בשלח': [
  'שבת שלום חברים, כאן טל מאופק את טל מנופים, ופרשת השבוע בשתי דקות: פרשת בשלח.',
  'העם יוצא ממצרים, ואלוקים מוביל אותו בעמוד ענן ביום ובעמוד אש בלילה. פרעה מתחרט, ורודף אחריהם עם כל הרכב.',
  'העם תקוע בין הים למצרים ומפחד. משה נוטה את ידו, הים נבקע, ובני ישראל עוברים ביבשה.',
  'המים חוזרים על המצרים, והעם שר את שירת הים: אז ישיר משה. ומרים לוקחת תוף, וכל הנשים יוצאות אחריה.',
  'במדבר מתחילים הקשיים: מים מרים במרה, ואחר כך רעב. אלוקים מוריד מן מהשמים, ובשישי לחם משנה לשבת.',
  'ברפידים אין מים, ומשה מכה בסלע ויוצאים ממנו מים.',
  'בסוף הפרשה עמלק תוקף. יהושע נלחם, ומשה מרים ידיים על ההר, וכשידיו כבדות, אהרן וחור תומכים בהן.',
  'מה לוקחים לשבוע? לפעמים צריך פשוט להתקדם, והדרך נפתחת. ומי שעייף, צריך חברים שיחזיקו לו את הידיים.',
  'שבת שלום ומבורכת מכל הצוות של אופק את טל מנופים.'],
}


# 4.12 Tal: the same parasha in English too (edge-tts male voice, typewriter, LTR). Key = Hebrew name.
PE = {
 'וישלח': ('Vayishlach', [
  'Shabbat shalom friends, this is Tal from Ofek et Tal Cranes, with the Torah portion in two minutes: Vayishlach.',
  'Jacob returns home after twenty years with Laban, and hears that his brother Esau is coming with four hundred men.',
  'He prepares three ways: generous gifts, prayer, and splitting the camp in two, so that one half can escape.',
  'At night Jacob is alone and wrestles a man until dawn. He does not give up, and receives a new name: Israel.',
  'In the morning, instead of war, the brothers meet, hug and cry. Esau goes back to Seir and Jacob continues on his way.',
  'There are hard moments too: what happened to Dinah in Shechem, and Rachel dying on the road while giving birth to Benjamin.',
  'What do we take for the week? Prepare well, never quit halfway, and sometimes the scariest meeting ends with a hug.',
  'Shabbat shalom from all of us at Ofek et Tal Cranes.']),
 'וישב': ('Vayeshev', [
  'Shabbat shalom friends, this is Tal from Ofek et Tal Cranes, with the Torah portion in two minutes: Vayeshev.',
  'Jacob loves Joseph more than all his sons and makes him a coat of many colors. The brothers are jealous, and Joseph tells them dreams where they bow to him.',
  'The brothers throw Joseph into a pit, then sell him to traders on their way to Egypt. To Jacob they bring the coat dipped in blood.',
  'In the middle comes the story of Judah and Tamar, where Judah admits his mistake and says: she is more right than I.',
  'In Egypt Joseph rises in the house of Potiphar, but a false accusation sends him to prison.',
  'Even there he does not give up. He explains the dreams of the butler and the baker, and asks: remember me.',
  'And the last verse: the butler did not remember Joseph, and forgot him.',
  'What do we take for the week? Even when you fall into a pit, keep the faith. Good work always waits for its moment.',
  'Shabbat shalom from all of us at Ofek et Tal Cranes.']),
 'מקץ': ('Miketz', [
  'Shabbat shalom friends, this is Tal from Ofek et Tal Cranes, with the Torah portion in two minutes: Miketz.',
  'Pharaoh dreams of seven fat cows and seven thin ones, seven full ears of grain and seven thin ones. Nobody can explain it.',
  'The butler finally remembers Joseph. He is brought from prison and explains: seven years of plenty, then seven years of famine.',
  'Joseph also brings a work plan: store grain in the good years. Pharaoh appoints him second only to the king.',
  'When the famine comes, Joseph\'s brothers come down to buy food and do not recognize him. He recognizes them, and tests whether they have changed.',
  'He accuses them of spying, keeps Simeon, and demands that they bring young Benjamin.',
  'At the end, Joseph\'s cup is found in Benjamin\'s bag, and the tension is at its peak.',
  'This portion is usually read on Hanukkah. The lesson: plan right in good times, and you will stand strong in hard times.',
  'Shabbat shalom and happy Hanukkah from all of us at Ofek et Tal Cranes.']),
 'ויגש': ('Vayigash', [
  'Shabbat shalom friends, this is Tal from Ofek et Tal Cranes, with the Torah portion in two minutes: Vayigash.',
  'Judah steps forward and offers himself as a slave instead of Benjamin. He will not go back to his father without the boy.',
  'Joseph cannot hold back. He sends everyone out and tells his brothers: I am Joseph. Is my father still alive?',
  'The brothers are shocked and afraid, but Joseph calms them: it was not you who sent me here, but God, to save lives.',
  'Jacob hears that Joseph is alive and cannot believe it, until he sees the wagons Joseph sent, and his spirit comes back to life.',
  'The whole family, seventy souls, goes down to Egypt. Joseph and Jacob meet after twenty two years, with long tears.',
  'What do we take for the week? Take responsibility like Judah, and forgive like Joseph. That is how you build a family, and a business.',
  'Shabbat shalom from all of us at Ofek et Tal Cranes.']),
 'ויחי': ('Vayechi', [
  'Shabbat shalom friends, this is Tal from Ofek et Tal Cranes, with the Torah portion in two minutes: Vayechi.',
  'Jacob lives in Egypt seventeen years, and near the end he makes Joseph swear to bury him in the Land of Israel.',
  'He blesses Joseph\'s sons, Ephraim and Manasseh, putting the younger first. That is the blessing parents give children every Friday night.',
  'Then he gathers all twelve sons and gives each one a blessing that fits exactly who he is.',
  'Jacob passes away, and a great procession carries him to the Cave of Machpelah in Hebron.',
  'The brothers fear Joseph will now take revenge, but he promises to take care of them and their children.',
  'Joseph also passes away and asks: when you leave Egypt, take my bones with you. And so ends the book of Genesis.',
  'What do we take for the week? Everyone has his own talent, and a family is strong when each one is in the right place.',
  'Shabbat shalom from all of us at Ofek et Tal Cranes.']),
 'שמות': ('Shemot', [
  'Shabbat shalom friends, this is Tal from Ofek et Tal Cranes, with the Torah portion in two minutes: Shemot.',
  'A new king rises in Egypt who does not know Joseph. He enslaves the Israelites with hard labor and orders every newborn boy thrown into the Nile.',
  'Yocheved hides Moses for three months, then places him in a basket on the river. Pharaoh\'s daughter finds him and raises him in the palace.',
  'Moses grows up, sees an Egyptian beating a Hebrew, and steps in. He flees to Midian, marries Tzipporah and shepherds Jethro\'s flock.',
  'In the desert he sees a bush on fire that does not burn. There God tells him: go to Pharaoh and bring My people out of Egypt.',
  'Moses refuses: who am I? They will not believe me, and I am slow of speech. God gives him signs, and his brother Aaron to speak with him.',
  'Pharaoh only makes the work harder, and the people are angry. Moses asks: why have You done harm to this people?',
  'What do we take for the week? Even if you feel you are not right for the job, you can lead. A hard start is not the end of the story.',
  'Shabbat shalom from all of us at Ofek et Tal Cranes.']),
 'וארא': ('Vaera', [
  'Shabbat shalom friends, this is Tal from Ofek et Tal Cranes, with the Torah portion in two minutes: Vaera.',
  'God promises Moses four expressions of redemption. From here come the four cups of wine at the Passover Seder.',
  'Moses and Aaron come to Pharaoh. Aaron\'s staff becomes a serpent, the magicians do the same, but Aaron\'s staff swallows theirs.',
  'The plagues begin: the Nile turns to blood, then frogs everywhere, in the houses, in the beds and in the ovens.',
  'Then lice, wild beasts, disease in the cattle, boils, and hail with fire inside it. The magicians admit: this is the finger of God.',
  'Each time Pharaoh promises to let the people go, and when the plague ends he changes his mind.',
  'What do we take for the week? Do not wait for the next plague to do the right thing. If you promise, keep it.',
  'Shabbat shalom from all of us at Ofek et Tal Cranes.']),
 'בא': ('Bo', [
  'Shabbat shalom friends, this is Tal from Ofek et Tal Cranes, with the Torah portion in two minutes: Bo.',
  'The last three plagues: locusts that eat everything the hail left, and a darkness so heavy no one can move. But the Israelites had light in their homes.',
  'Here the people receive their first commandment: this month shall be the first of months. We start counting our own time.',
  'Each family takes a lamb for the Passover offering, and puts some of its blood on the doorposts.',
  'At midnight comes the plague of the firstborn. Pharaoh rises in the night and says: get up and leave.',
  'The Israelites leave in a hurry. The dough has no time to rise, and that is the matzah.',
  'What do we take for the week? Freedom starts with managing your own time. And when the moment comes, you go, even if not everything is perfect.',
  'Shabbat shalom from all of us at Ofek et Tal Cranes.']),
 'בשלח': ('Beshalach', [
  'Shabbat shalom friends, this is Tal from Ofek et Tal Cranes, with the Torah portion in two minutes: Beshalach.',
  'The people leave Egypt, led by a pillar of cloud by day and a pillar of fire by night. Pharaoh regrets it and chases them with all his chariots.',
  'The people are stuck between the sea and the Egyptians. Moses raises his hand, the sea splits, and they cross on dry land.',
  'The waters return over the Egyptians, and the people sing the Song of the Sea. Miriam takes a drum and all the women follow her.',
  'In the desert the troubles start: bitter water, then hunger. God sends manna from heaven, and a double portion on Friday for Shabbat.',
  'At the end Amalek attacks. Joshua fights, and Moses raises his hands on the hill. When his hands get heavy, Aaron and Hur hold them up.',
  'What do we take for the week? Sometimes you just need to move forward, and the way opens. And when you are tired, you need friends to hold your hands up.',
  'Shabbat shalom from all of us at Ofek et Tal Cranes.']),
}

def next_parasha():
    f = datetime.date.today(); f += datetime.timedelta(days=(4 - f.weekday()) % 7)   # the coming Friday (Saturday -> next week)
    u = 'https://www.hebcal.com/shabbat?cfg=json&geonameid=293397&M=on&lg=he&gy=%d&gm=%d&gd=%d' % (f.year, f.month, f.day)
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'ofek-bot'}), timeout=30))
    for it in d.get('items', []):
        if it.get('category') == 'parashat':
            return it.get('hebrew', it.get('title', '')).replace('פרשת', '').strip()
    return ''


def new_job():
    name = next_parasha(); lines = P.get(name)
    if not lines:
        print('NO SUMMARY for', repr(name)); open('state/parasha_missing.txt', 'a').write(name + '\n')
        sys.exit(1)   # 4.12: fail the run so the health check emails Tal (a missing summary used to pass silently)
    jid = 'r%s650' % datetime.date.today().strftime('%y%m%d')
    json.dump({'id': jid, 'title': 'פרשת %s בשתי דקות' % name, 'lines': lines, 'lang': 'he', 'kind': 'diary', 'typewriter': True,
               'parasha': name}, open('jobs/%s.json' % jid, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open('state/pending.txt', 'a').write(jid + '\n'); print(jid, name)
    if name in PE:   # 4.12 Tal: English version too (rendered by dub.yml with an edge-tts male voice, no Soniox)
        en_name, en_lines = PE[name]; eid = 'en-' + jid
        json.dump({'id': eid, 'title': 'Torah portion %s in 2 minutes' % en_name, 'lines': en_lines, 'lang': 'en', 'kind': 'diary',
                   'typewriter': True, 'tts': 'edge', 'voice': 'en-US-GuyNeural', 'parasha': name},
                  open('jobs/%s.json' % eid, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open('state/pending_edge.txt', 'a').write(eid + '\n'); print(eid)


if __name__ == '__main__' and sys.argv[1:] == ['new']: new_job()
if __name__ == '__main__' and sys.argv[1:2] == ['en']:   # python parasha.py en <hebrew job id> -> English job for an existing Hebrew one
    hj = json.load(open('jobs/%s.json' % sys.argv[2])); en_name, en_lines = PE[hj['parasha']]; eid = 'en-' + hj['id']
    json.dump({'id': eid, 'title': 'Torah portion %s in 2 minutes' % en_name, 'lines': en_lines, 'lang': 'en', 'kind': 'diary', 'typewriter': True,
               'tts': 'edge', 'voice': 'en-US-GuyNeural', 'parasha': hj['parasha']}, open('jobs/%s.json' % eid, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open('state/pending_edge.txt', 'a').write(eid + '\n'); print(eid)
