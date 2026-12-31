# Trash-talk phrasebook (v1, 2026-12-10) — lighthearted, specific, hooper voice

Kai: "use language that real basketball players use on each other… friendly trash talk… steal from top comments."
Rules: specific > generic · tease the play, never a real person's body/identity · damage words win
(BROKE / COOKED / ENDED / SAVAGE) · ≤ 7 words per card · hypothesis until tested.
Sources: Claude's draft + world caption patterns. To be extended
with real top comments (see `research/viral-xray-v2.md` when it exists).

## ⚠️ Curation update (GPT cringe autopsy, 2026-12-10)
RETIRE: "call his ankles an ambulance" · "OUT for the season" · "still looking for his ankles" · "Not in my house" ·
"Gravity is optional" · "Wet. 💧" / "Nothing but nylon" as hooks · "Wrong answers get an airball" · "Coach by day,
menace by night" · "Laundry-commercial clean" · "That ball got DEPORTED" (→ "That shot got a full refund"; no
immigration jokes). PREMIUM 15 + deadpan register were kept for later.

## Tone (Kai, 2026-12-10): funny, never mean — you chuckle inside
Two directions, both witty: **teasing** the defender (lighthearted, never hurtful) AND **hype** for something
mind-blowing (supportive, funny). Coach has sick dunks → celebrate them in the same voice.

## Hype — supportive-witty (for Coach's sick plays)
- "Coach by day, menace by night 😤"
- "That's a COACH?? 😳"
- "He didn't dunk it, he MAILED it 📬"
- "Somebody check on the rim 😭"
- "Gravity is optional for this man"
- "Respectfully… what was that 😭"
- "Clean. Laundry-commercial clean 🧺"
- "Coach woke up and chose violence"
- "NBA scouts, this is your sign 👀"

## Ankle-breakers / crossovers
- "Somebody call his ankles an ambulance 🚑"
- "His ankles filed a police report 😭"
- "Ankles: OUT for the season"
- "He's still looking for his ankles 😭"
- "Bro sat down to watch the rest 😭"
- "Defender started breakdancing 💀"
- "Sent to the shadow realm"
- "He's gonna say he slipped 😭" / "'I slipped' — him, probably"
- "Floor seats, courtesy of [name] 🎟️"
- "Gravity switched teams for a sec"

## Blocks
- "Return to sender 📦"
- "Not in my house 🏠"
- "That ball got DEPORTED 😭"
- "He'll see that block in his dreams"
- "Bro asked the rim, the rim said no"
- Antidote turn: "There's a cheat code for this 👇" / "This is why pump fakes exist 👇"

## Coach POV — deadpan first person (Kai's discovery, 2026-12-10) ⭐
- "LaMelo inspired me to open a travel agency ✈️" — Kai: "I would instantly start laughing". The coach reacting in his
  own voice + an impossible picture = the strongest pattern so far.

## Travel / gather debates
- "He took more steps than my Fitbit 😭"
- "That's not a gather, that's a road trip 🧳"
- "Steps: 4. Whistles: 0."
- "Bro needed a passport for that one"
- "Count his steps. Then count again. 👀"
- Coach turn: "The gather is FREE. Here's why 👇" / "The rule nobody at your gym knows 👇"

## Carry / palming
- "Palm reading session 🔮"
- "Carried it like groceries 🛒"
- "Hand under the ball? That's a carry-on 🧳"

## Fails / airballs / bloopers
- "He tried THAT in a real game 💀"
- "The backboard said no"
- "The rim saw him coming and moved"
- "This is why your coach makes you do layup lines 😭"

## Shooting / swishes / fadeaways
- "Nothing but nylon 🎯" · "Wet. 💧" · "Didn't even ask the rim"
- RECEIPT jokes: "LeBron owes Coach tuition 😤" · "Coach is waiting on his royalty check 😤" ·
  "Coach taught this in 2022. Just saying. 👀"

## Nickname compounding (world-data pattern: LeFadeaway, LeChasedown, LeDoubleJump)
- "LeTravel?" · "The Coach Special" · "Villain arc unlocked" · "Generation of miracles" (anime nod)

## Send lines — ONLY with a specific persona (no generic "send to bro")
- "Send this to the guy at your gym who calls travel on EVERYTHING"
- "Send this to your friend who says 'I slipped'"
- "For the teammate who pump-fakes… and STILL gets blocked"
- "For the guy who 'only plays defense' 😭"
- "For your friend who's '6'2 in shoes'"

## End questions (two camps — answer only in the pinned comment)
- "Travel or legal? Wrong answers get an airball 😭"
- "Who cooked harder — him or Coach? 👇"
- "Legal or nah? And WHY? 👇" (19M pattern)
- "Rewatch. Count his steps. 👀" (loop)

## Mined from real fans (2026-12-10)

**How it was mined.** (a) TikTok comments: we sent ONE plain unauthenticated request per hook video
(`/api/comment/list/?aweme_id=VIDEO_ID` and `…VIDEO_ID`, count=50). Both came back HTTP 200 with
`{"status_code":5,"status_msg":""}` and no comments, so the endpoint needs signed parameters or a session. **We stopped
there** (no signing, no tokens, no login, no workarounds); the third id was not tried. (b) Instead, real fan lines were
taken from news roundups that quote fan tweets ("fans react", "Twitter reacts"). Quotes are exact; `[…]` = cut for
length. **Clean filter:** lines about violence ("murder", "killed a man", "dead body"), sex, slurs, or bodies/identity
were dropped even when they were the most-liked. Several Sportskeeda pages returned 403 to our fetcher, so for those
**only the headline quote** (the line the outlet chose as its title) is used and marked *(headline)*. Two lines come
from a search snippet because the page itself was gone (404/410); they are marked *(snippet, unverified)*.

### Ankle-breakers / crossovers
| Line (exact) | Who / moment | Source |
|---|---|---|
| "Wesley Johnson has to go into a witness protection program." | Jemele Hill, Harden crossover 2018 | [CBS Baltimore](https://www.cbsnews.com/amp/baltimore/news/social-media-reacts-to-james-hardens-crossover-on-wes-johnson), [Okayplayer](https://www.okayplayer.com/sports/james-harden-crossover-jokes.html) |
| "Wesley Johnson to his teammates, after James Harden crossed him into next century" | @NOTSportsCenter | [ClutchPoints](https://clutchpoints.com/twitter-reactions-james-harden-crossover-wesley-johnson) |
| "Also James harden sent Wesley Johnson back to Syracuse with that ankle breaker lmao" | @StrikaNation24_ | ClutchPoints (same) |
| "That trainer needa trainer" | @idrism1990, Ja Morant crosses his trainer | [Fadeaway World](https://fadeawayworld.net/nba-fans-react-to-ja-morant-breaking-his-trainers-ankles-that-trainer-need-a-trainer) |
| "Hey Mr. Miyagi… Your fired! The student is now the teacher! 😂" | @jtribofficial, same clip | Fadeaway World (same) |
| "Bros trainer is kyrie harden" | @Gimepls, same clip | Fadeaway World (same) |
| "He Said We Done With That DRILL! DAMN!" | @SMASHBOOGIE2, same clip | Fadeaway World (same) |
| "Kevin Durant Had that man thinking about life" | @ShubzLDN, KD on Gafford | [ClutchPoints](https://clutchpoints.com/nets-news-nba-world-reacts-to-nasty-kevin-durant-ankle-breaker) |
| "Goodnight, Luka" | @HillaryOdh, Jaylen Brown on Luka 2024 | [SI](https://www.si.com/nba/2024/01/23/jaylen-brown-broke-luka-doncic-ankles-fans-awe) |
| "I ain't got do Luka too bad cuz I like him but…. \*plays espn top10 sound" | @_MarioThuggin | SI (same) |
| "why am i just now finding out that Jaylen Brown fathered Luka today 💀" | @MervinBustmante | SI (same) |
| "never has someone begged the basketball gods for their opponent to miss the shot more than Thanasis Antetokounmpo […] on his knees there kissing the floor from that Kyrie crossover." | @WorldWideWob | [SI](https://www.si.com/nba/pacers/news/nba-playoffs-nets-bucks-twitter-is-going-nuts-over-kyrie-irvings-ankle-breaker) |
| "KYRIE MADE HIM FALL" | @TalkinNets | SI (same) |

### Blocks
| Line (exact) | Who / moment | Source |
|---|---|---|
| "Dad blocking his 5 year old kid 🤣" | @damish_1, Wemby standing block | [SI](https://www.si.com/nba/victor-wembanyama-casual-standing-block-vs-hornets-fans-in-awe) |
| "His heel didn't even come up. lmao" | @JayViperTV, same | SI (same) |
| "That's not fair" | @Listogetsit, same | SI (same) |
| "Wemby: hey I'm 7' 3\" / Jarrett Allen: [image]" | @membersonlydave, Allen stuffs Wemby | [SI](https://www.si.com/nba/2024/01/08/cavaliers-jarrett-allen-spurs-victor-wembanyama-above-rim-block) |
| "Wemby tasting his own medicine!" | @Theland_Insider | SI (same) |
| "Jarrett Allen will really jump with anybody" | @803Underdawg | SI (same) |
| "Jarrett Allen will have one of the coldest block highlights when he retires" | @H__Gerry | SI (same) |
| "Iguodala seeing that Giannis block [image]" | @PardonMyMeme, Giannis block, 2021 Finals | [SI](https://www.si.com/nba/pacers/onsi/news/nba-finals-bucks-suns-twitter-is-freaking-out-over-giannis-antetokounmpos-huge-block) |
| "GIANNIS MADE THE GAME 7 LEBRON BLOCK" | @nathanmarzion | SI (same) |
| "Get That Weak Stuff Out" *(headline)* | Wemby blocks Chet | [Pinkvilla](https://www.pinkvilla.com/sports/get-that-weak-stuff-out-victor-wembenyamas-brilliant-block-on-chet-holmgren-sparks-wild-reactions-from-nba-fans-1282818) (page 404 now) |

### Travel / gather
| Line (exact) | Who / moment | Source |
|---|---|---|
| "That's not a travel, that's a pilgrimage." | fan comment, Grayson Allen step-back-step-through | [Fadeaway World](https://fadeawayworld.net/nba/minnesota-timberwolves/nba-fans-baffled-as-grayson-allen-steps-back-then-forward-using-an-outlandish-move-against-timberwolves) |
| "Dude did a WORLD TOUR holding that ball like a baby […]" | fan comment, same | Fadeaway World (same) |
| "Just give the refs the day off. Actually looks like they've done that all on their own." | fan comment, same | Fadeaway World (same) |
| "Impressive footwork. I didn't know he had that in the bag." (deadpan) | fan comment, same | Fadeaway World (same) |
| "That's the sh\*t the IG hoopers be doing, saying 'this actually isn't a travel.'" | fan comment, same | Fadeaway World (same) |
| "Bro traveled like Moses in the desert" *(headline)* | Rudy Gobert non-call | [Sportskeeda](https://www.sportskeeda.com/basketball/news-bro-traveled-like-moses-desert-nba-fans-splits-rudy-gobert-escapes-blatant-travel-violation) |
| "Y'all need to GATHER some knowledge on traveling!" | @haiti4eva, LeBron gather debate | [The Cold Wire](https://www.thecoldwire.com/fans-react-to-lebron-james-wild-travel-call/) |
| "No wonder they walk so much, mans is training it 😂" | @TaeMurray10, Ja's trainer clip | Fadeaway World (Ja, above) |
| "That boy needa work on his foot work. Buddy traveled off the catch" | @dr0n__, same | Fadeaway World (same) |
| "Throw away the entire basketball rule book at this point" | fan comment | [BroBible](https://brobible.com/sports/article/nba-completely-given-up-traveling-rule-violation/) |
| "DID YOU BRING A PASSPORT WITH YOU?" | Bulls TV announcer (not a fan), LeBron | The Cold Wire (same) |
| "Giannis just unlocked the Eurostep DLC: 6 steps, 0 travel calls." *(snippet, unverified)* | meme, Giannis vs Knicks 2025 | NESN (page 404 now) |

### Carry / palming (thin — fans mostly get angry here, not funny)
| Line (exact) | Who / moment | Source |
|---|---|---|
| "15 yard carry by LeBron James …. 1st down Lakers" | @SeattleRicky206 | The Cold Wire (above) |
| "Illegal screen and carry is insane" *(headline)* | Jaylen Brown | [Sportskeeda](https://sportskeeda.com/basketball/jaylen-brown-gets-lambasted-fans-egregious-carry-5-feet-nba-referee-illegal-screen-carry-insane) |

### Fails / airballs / missed dunks
| Line (exact) | Who / moment | Source |
|---|---|---|
| "It's like his arms and feet strongly disagree about where the hoop is." | fan comment, Simmons airball | [Fadeaway World](https://fadeawayworld.net/nba-fans-destroy-ben-simmons-after-another-clip-of-him-shooting-an-airball-went-viral-even-westbrook-would-giggle-at-this) |
| "Even Westbrook would giggle at this." | fan comment, same | Fadeaway World (same) |
| "Imagine being an NBA player missing an uncontested 5 footer by that much" | @RealShawnFerris | [SI](https://www.si.com/mlb/ben-simmons-airball-nikola-jokic-nuggets-clippers-fans-roasted) |
| "Ben Simmons COOKED Nikola Jokic 🤯🔥" (ironic, on an airball) | @BricksCenter | SI (same) |
| "Nothing but floor" *(headline)* | Druski airball, Celebrity Game | [Sportskeeda](https://sportskeeda.com/basketball/news-nothing-floor-nba-fans-stitches-druski-embarrassingly-airballs-3-celebrity-all-star-game) |
| "Man steps to the line like the rim just insulted his family" *(headline)* | Mitchell Robinson FT airball | [Sportskeeda](https://www.sportskeeda.com/basketball/news-man-steps-line-like-rim-just-insulted-family-nba-fans-go-wild-bets-mitchell-robinson-airballing-free-throw-game-4) |
| "He makes Shaq look like Steph Curry" *(headline)* | same | [Sportskeeda](https://www.sportskeeda.com/basketball/news-he-makes-shaq-look-like-steph-curry-nba-fans-brutally-troll-knicks-mitchell-robinson-airballing-free-throw-consecutive-games) |
| "Never seen anyone airball a f\*\*king dunk" *(headline)* | Gobert misses whole rim | [Sportskeeda](https://www.sportskeeda.com/basketball/news-rudy-gobert-s-botched-play-point-blank-range-fans-roasting-dpoy-favorite-never-seen-anyone-airball-f-king-dunk) |
| "Hey @KingJames this you???" | @Baseless22, LeBron blown dunk | [CBS Sports](https://www.cbssports.com/nba/news/watch-lebron-james-misses-wide-open-dunk-and-twitter-goes-nuts) |
| "LeBron James missing a dunk WITH AUTHORITY" | @InsideHoops | CBS Sports (same) |
| "IF KYRIE MADE THAT 😱" (near-miss format) | @espn (media) | SI Kyrie (above) |
| "the king of 'almost'" *(snippet, unverified)* | Ja's missed poster attempt | SI Grizzlies page (410 now) |

### Posters / dunks
| Line (exact) | Who / moment | Source |
|---|---|---|
| "Illegal in Canada! Sorry🤷‍♀️" | @bridgecarleton, Ant on Yuta 2021 | [Fadeaway World](https://fadeawayworld.net/timberwolves-twitter-after-anthony-edwards-dunk-is-this-legal-in-the-us-or-canada) |
| "Yuta was -10 while Edwards was -13 so who really got sent to the shadow realm" | @BlakeMurphyODC | [FanSided](https://fansided.com/2021/02/20/anthony-edwards-timberwolves-dunk-raptors/) |
| "NBA Twitter sending Yuta Watanabe to the gulag after Anthony Edwards dunked on him" | @KingJosiah54 | FanSided (same) |
| "\*record scratch\* / \*freeze frame\*" | @AnthonyIrwinLA | FanSided (same) |
| "Bruh, I'm not even a Raptors fan and this hurts me 😢🤮" | @theR5archives | Fadeaway World (same) |
| "ANTHONY EDWARDS HE HAS A FAMILY" | Jomboy Media, Ant on Jaxson Hayes | [SI](https://www.si.com/nba/anthony-edwards-dunk-jaxson-hayes-game-2-lakers-wolves-fans-react-poster) |
| "He really ran into that man in mid air and just pushed thru him. Anthony Edwards is a flying running back." | myles brown | SI (same) |
| "YOU JUMP WITH ANTHONY EDWARDS YOU GET PUT ON A POSTER" | Shahbaz Khan | SI (same) |
| "WIGGINS TOLD LUKA TO GET UP" | Chris Montano, Wiggins on Luka 2022 | [Yahoo](https://sports.yahoo.com/nba-twitter-reacts-andrew-wiggins-051958951.html) |
| "ANDREW WIGGINS DUNKED HIM INTO BITS AND PIECES" | Shea Serrano | Yahoo (same) |
| "Wiggins attacked the rim with disrespect on his heart" | Marcus Thompson | Yahoo (same) |
| "WIGGINS JUST BANISHED THE MAVS INTO THE SHADOW REALM WITH THAT DUNK DAAAAMN" | Daniel Hardee | Yahoo (same) |
| "I wish I had those bunnies." | **Luka himself**, the guy who got dunked on (good-sport line) | Yahoo (same) |
| "I have watched this no less than 1000 times" | @sam_auer12, Coby White on Wemby | [SI](https://www.si.com/nba/bulls-coby-white-posterized-victor-wembanyama-nba-fans-loved-it) |
| "Dunk on that 7 footer🔥" | @PancakeSyrupNFT | SI (same) |
| "Lmfao bro fell down like a cartoon" *(headline)* | Aaron Gordon on Chet | [Sportskeeda](https://www.sportskeeda.com/basketball/news-lmfao-bro-fell-like-cartoon-nba-fans-disbelief-aaron-gordon-terrorizes-chet-holmgren-poster-dunk) |
| "Put him in the dunk contest" *(headline, ironic)* | Jokic poster attempt on a teammate | [Sportskeeda](https://sportskeeda.com/basketball/news-put-dunk-contest-nba-fans-hilariously-react-nikola-jokic-poster-attempt-6-foot-11-teammate) |
| "Klutch & Bron would have this taken off the internet" *(headline)* | Ant on KD | [Sportskeeda](https://sportskeeda.com/basketball/news-klutch-bron-taken-internet-nba-fans-go-wild-anthony-edwards-posterizing-kevin-durant) |

### Swishes / tough shots
| Line (exact) | Who / moment | Source |
|---|---|---|
| "Nikola Jokic after the other team plays 23.9 seconds of PERFECT defense" | @HaterReport_, Jokic corner 3 over Ayton | [SI](https://www.si.com/nba/nikola-jokic-swishing-corner-three-over-deandre-ayton-fans-react) |
| "If I was a Jokic hater I'm not sure I'd ever be able to watch him play basketball. I'd be furious 😂😂" | @livmoods | SI (same) |
| "Jokic is not real." | @stoolgambling | SI (same) |
| "Nikola Jokic makes me laugh more with his ridiculousness than any other player ever" | @KyleStan94 | SI (same) |
| "Steph Curry tonight: […] Made first career buzzer beater / Sent countless tweets back to the drafts" | @statmuse (media) | [Yahoo](https://sports.yahoo.com/nba-twitter-reacts-steph-curry-064342267.html) |
| "Well that will look good on the MVP reel" | @Wittnessed | Yahoo (same) |

**Count: 73 lines** (ankle 13 · block 10 · travel 12 · carry 2 · fail 12 · poster 18 · swish 6; announcer/media lines labelled).

### Patterns — what makes a top comment funny
1. **Fake official consequence.** Turn the play into paperwork or punishment: "witness protection program", "sent … back to
   Syracuse", "to the gulag", "shadow realm", "Illegal in Canada! Sorry". → Coach version: *"His ankles just filed a
   report 📝"*, *"Defender's been reassigned to the bench"*.
2. **Rename the act with a bigger word from another world.** "not a travel, that's a pilgrimage", "WORLD TOUR",
   "Moses in the desert", "15 yard carry… 1st down", "flying running back", "Nothing but floor". One noun swap = the joke.
3. **Mini-scene / meme frame instead of an adjective.** "[victim] to his teammates after…", "[player] after the other
   team plays 23.9 seconds of PERFECT defense", "Wemby: hey I'm 7'3 / Jarrett Allen: [pic]", "\*record scratch\*
   \*freeze frame\*", "Iguodala seeing that block". The viewer finishes the joke — that is why people reply.
4. **Role reversal / family.** "Dad blocking his 5 year old kid", "That trainer needa trainer", "The student is now the
   teacher", "fathered". **This is our format's native joke** (coach ↔ player): *"Coach needs a trainer? Nah — the NBA
   needs Coach 😤"*, *"The student became the teacher. Then the teacher came back 👀"*.
5. **The tiny true detail + deadpan.** "His heel didn't even come up.", "Goodnight, Luka", "That's not fair",
   "Impressive footwork. I didn't know he had that in the bag." Short, specific, calm. Rewatch confessions ("I have
   watched this no less than 1000 times") are the comment we want to provoke (loop!).
- Also: the **victim's good-sport line** ("I wish I had those bunnies" — Luka) is the cleanest way to tease without
  being mean. Angry ref takes ("WHAT ARE WE EVEN DOING?!") get shared but are not funny — avoid as card text.
