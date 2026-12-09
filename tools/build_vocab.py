"""生成内置四六级速查词表 data/cet_vocab.csv（word, cet4_star, cet6_star）。

说明：
  本脚本内置一份精选的常见四六级词汇，按常见度粗略分为 3 档（5/4/3 或 4/3/2 星），
  用于开箱即用的“四六级频率星标”。
  如需基于真实语料词频的精确星标，请使用 tools/build_vocab_from_ecdict.py
  （需要联网下载 ECDICT 或本地已有 ecdict.csv）。二者输出格式一致，可直接替换本文件。
"""

from __future__ import annotations

import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUT_FILE = BASE_DIR / "data" / "cet_vocab.csv"

# 四级词（同时属于六级范围）。大致由高频到低频排列，按三等分赋 5/4/3 星。
LEVEL4 = """
ability absorb abstract abundant academic accept access accident accompany accomplish
account accurate achieve acquire adapt adequate adjust admire admit adopt advance advantage
advertise affect afford agency alter alternative amount analyze ancient announce annual
anxious apologize apparent appeal appear application apply appoint appreciate approach
appropriate approve argue arise arrange arrest artificial aspect assess assist associate
assume attach attack attempt attend attitude attract authority automatic available average
aware balance bargain barrier basis behave belief benefit blame boost borrow brief broad
budget burden calculate campaign cancel candidate capable capacity capture career category
cautious celebrate challenge character charge chemical circumstance cite civil claim
classify client climate combine comment commercial commit communicate community compete
complain complex component concept concern conclude conduct confidence confirm conflict
confuse connect conscious consequence consider consist constant construct consult consume
contact contain contemporary content context contract contrast contribute convenient
convert convince cooperate coordinate corporate correct crisis critical crucial cultivate
curious current damage danger data debate decade decline decrease dedicate defend define
delay deliberate deliver demand demonstrate deny depend deposit derive deserve desire
despite destroy detail detect determine devote device digital dimension diminish direct
disaster discipline dismiss display dispute distinct distinguish distribute diverse divide
domestic dominate draft dramatic durable dynamic eager economic edit educate efficient
elect element eliminate emerge emphasis employ enable encounter encourage enhance enormous
ensure enterprise entire equip equivalent error escape essential establish estimate
evaluate eventually evidence evolve exceed excellent exchange exclude execute exhibit
expand expense expert explicit exploit explore expose extend external extreme facility
factor faculty faith familiar fascinating fatal favor feasible feature federal finance
flexible focus forbid forecast former fortune foundation frequent frustrate function
fundamental gain gap generate genuine glance global govern gradually grant grateful
guarantee guilty handle harmony harsh hesitate highlight hire honest horizon humble
identify ignore illustrate imagine imitate immediate impact implement imply impose impress
incident indicate individual inevitable infer influence inform initial inject innovation
input inspect inspire install instance instinct institution instruct insult insurance
intellectual intend intense interpret interrupt invest investigate involve isolate issue
item joint journal judge justify keen label labor launch legal legislation license link
literature loan locate logical loyal maintain major manage manual margin mature maximum
mechanism media medical mental mention mere migrate minimum minor mission mobile mode
modify monitor motivate mutual negotiate neutral nevertheless normal notion numerous obey
object observe obtain obvious occupy occur offend operate opinion oppose option ordinary
organize origin outcome overall overcome overlook owe participate particular passion
passive patient pattern perceive perform permanent permit persist personal persuade phase
phenomenon philosophy physical policy portion positive possess potential practical precise
predict prefer prejudice presence preserve pressure previous primary principle priority
private procedure proceed profession profit progress prohibit promote prompt proof proper
property propose prospect protect prove provide publish purchase pursue qualify quantity
quit quote random range rank rapid rare rate react realize reasonable recall recognize
recommend recover reduce refer reflect reform refuse regard region register regret regular
regulate reject relate release relevant reliable relief rely remark remind remote repair
replace represent reputation require rescue reserve resist resolve resource respond
responsible restore restrict result retain reveal revenue reverse review revolution reward
rigid role rough route routine rural satisfy scale scene schedule scheme scope section
secure seek select senior sensible sensitive separate sequence series session settle
severe shift shortage shrink sight signal significant similar simulate site slightly
smooth solution specific specify spirit split stable standard statistics status steady
stimulate strategy stress strike structure struggle subject submit substance substitute
subtle succeed sufficient suggest summarize supply support suppose surface surround survey
survive suspect sustain switch symbol sympathy tackle talent target technical technique
temporary tend tension terminal territory theme theory threaten thus tolerate trace
tradition transfer transform translate transport treat trend trial trigger typical
ultimate undergo undermine undertake uniform unique universal urgent utilize vague valid
vary vast vehicle venture verify version victim violate virtual virtue visible vision
vital vivid volume voluntary vote vulnerable wage warn waste weaken wealth weapon weigh
welfare whereas widespread willing witness wonder worth yield
"""

# 六级专属词（不在四级词表中，cet4_star = 0）。由易到难三等分赋 4/3/2 星。
LEVEL6 = """
abolish abortion abrupt absurd abundance accessory acclaim accommodate accordance accountable
accumulate accusation acknowledge acquaint acquisition acute adhere adjacent administer
adolescence advent adversary aesthetic affiliate affirm aggravate agitate alleviate alliance
allocate allowance allude ally aloof ambiguous amend ample analogy anonymous anticipate
apparatus appraisal apt arbitrary arena arrogant articulate ascend ascertain ascribe aspire
assault assert asset assimilate astronomy asylum attain authentic autonomy auxiliary avert
aviation awe bacteria ballot bankrupt barren batch bewilder bias blend blunt bonus boundary
brink brutal bulk bureaucracy burst candidate cease chronic circulate civilian cling
coherent coincide collaborate collide commence commodity compel compensate competent compile
complement compliment comply compel compose comprehend compulsory conceal concede conceive
concise condemn confer confess confine conform confront congenital conquer conscience
consecutive consensus consent conserve consolidate conspicuous constitute constrain
contaminate contemplate contempt contend contradict contravene controversy convene
converge conviction cordial correlate corrode crude cultivate curb cynical dazzle debris
deceive decent decisive decree dedicate deduce deem defect deficient deficit degrade
delegate deliberate denote depict deprive descend designate despise destined detach detain
deter deteriorate deviate devise devote diagnose dictate differentiate diffuse dilemma
dilemma diligent dilute discern disdain disgrace disguise dismay disperse displace dispose
disrupt dissolve distort distract distress disturb divert doctrine domain drastic dubious
eccentric eclipse ecology edible efficiency elaborate elevate elicit eligible eloquent
embark embody embrace emigrate eminent empirical enclosure endeavor endorse endure enforce
engage enhance enlist enroll ensue entail enterprise enthusiasm entity entrepreneur
envisage epidemic equilibrium equity erode erupt escort essence esteem eternal ethical
evacuate evaporate evoke excel exceptional excess exclusive exempt exert exile exotic
expedition expel expend expertise expire explicit exploit exquisite extinct extract
fabricate facilitate faction fallacy fascinate fatigue feasible feign fertile feudal
fiscal flaw flee flourish fluctuate foam forge formidable forsake fortnight fossil foster
fraction fragile fragment fragrant fraud friction fringe frontier frustrate fugitive
furnish fuse futile galaxy gamble garment gauge generalize genetic genuine germ gigantic
glimpse gloomy gorgeous grant gregarious grief grim groan gross guarantee hamper handicap
harass harmony haunt hazard heighten heir hemisphere heritage hierarchy hinder hoist
homogeneous hostile hover humble humid humiliation hypothesis identical ideology idle
ignite illicit illuminate illusion immense immune impair impart impartial impatient
imperative implement implicit imply impose impulse incentive incessant incidence incline
incorporate incur indignant induce indulge inertia inevitable infamous infect infer
inferior infinite inflate inflict influential ingenious ingredient inherent inherit
inhibit initiate inject innate innocent innovate inquiry insane insert insight insistence
inspect install instinct insulate integral integrate integrity intervene intimate
intricate intrigue intrinsic intuition invade invalid inventory invert invisible invoke
irrigate jeoparize jeopardize jog junction jurisdiction jury justify keen kidnap kidney
lame latent lateral lavish lease legacy legitimate leisure lengthy lesion lessen liable
liberal linger literacy literal litter loan lobby lofty longitude loom lubricate lucrative
lure magnificent magnitude maintain majestic malicious mandate manifest manipulate
mansion manuscript marginal marine massive mastery maxim meadow meditate melancholy
menace merge merit mingle miniature minimal minimize miracle mischief miserable misery
misfortune mislead mobile mock moderate modest modify moisture molecule momentum monarch
monetary monopoly moral mortgage motive mould mount mourn muddle multiply murmur mutual
mysterious naive nasty navigate necessity negate neglect negligible negotiate nerve
neutral niche nightmare nominal nominate norm nostalgia notable notify notorious nourish
novelty nucleus nuisance numerous obedient obese oblige obscure obstacle obstruct offspring
omit onset opaque optimal option orthodox outbreak outfit outrage outset outskirts
outstanding overall overhead overlap overlook overt overthrow overwhelm owe paradox
parallel paralyze parliament partial participate particle partisan patent patriotic
patrol peculiar pedestrian peer penalty penetrate peninsula perceive perch perennial
perfume peril periodic peripheral perish permanent permeate perpetual perplex persevere
persist personnel perspective pertinent pervade pessimistic petition petty phase phenomenon
philosophy pierce pinch pioneer pirate pitfall plague plausible plea pledge plight plot
plunge poisonous polar poll pollute ponder portion portray posture potent potential
poverty pragmatic precaution precede precedent precise predecessor predicament predominant
preface prejudice preliminary premature premise premium prescribe preserve prestige presume
prevail prey primitive principal prior privilege probe proclaim procure prodigy proficient
profound prohibit prolong prominent promising propel propel proportion propose proposition
proprietor prosecute prospect prosper protest province provision provoke prudent publicity
pulse pump punctual purchase purify pursue puzzle qualification qualify quantitative
quarantine quarrel quest questionnaire quiver quota radiate radical rage raid rally random
ransom rational rattle ravage realm reap rebel recede recipe reciprocal reckless reckon
reconcile recruit rectify recur redeem redundant refine reflect refrain refuge refute
regime register regulate rehearse reign reinforce rejoice relapse relate relay relentless
relevant reliance relieve reluctant remedy remnant remote render renew renounce repel
reproach reputation resemble resent reserve reside resign resilient resist resolute
resolve resort respective restore restrain restrict resume retain retaliate retort retreat
retrieve reveal revenge revenue reverse revise revive revolt revolve rhetoric ridge
ridicule rigid rigorous riot ritual rival roam robust romantic rot rotate routine royal
rubbish rugged rupture rural sacred sacrifice safeguard sake salary sanction sanctuary
sane sarcastic satellite saturate savage scandal scar scarce scatter scenario scheme
scope scorn scramble scrap scrape screw scrutiny sculpt seal secure seduce segment seize
seminar sensation sensible sentiment sequence serene serial series sermon session severe
shatter shepherd shatter shield shift shiver shortage shrewd shrink shrug shun siege sigh
signify simulate simultaneous sincere situated skeleton sketch slap slaughter slender
slight slip slogan slot slump smash smuggle snap soar sober solemn solicit solitary
soothe sophisticated sovereign spacious span spark spatial specimen spectacular spectrum
speculate sphere spill spiral splendid spontaneous sprawl sprinkle spur spy squad squeeze
stability stagnant stain stake stale stall stammer stance staple startle starve statue
status steady steep steer stem stereotype sterile stern steward stiff stimulate stimulus
sting stipulate stir stoop straightforward strain strand strategic stray streamline
strengthen stride strife stringent strive stroll structural stubborn stumble stun sturdy
subdue subject subjective sublime submarine subordinate subscribe subsequent subside
subsidy substance substantial substitute subtle succession successive succumb suffice
sufficient suggest suicide suite summit summon superb superficial superior supervise
supplement suppress supreme surge surgeon surpass surplus surrender surround surveillance
susceptible suspend suspicion sustain swallow swamp swap swarm sway swift symmetry
sympathetic symptom syndrome synthesis systematic tackle tact tactic tag tame tangible
tariff tease tedious temper temperament temporary tempt tenant tendency tender tense
terminal terminate terrain terrify territory testify testimony textile texture theme
theoretical therapy thereby thermal thesis thorough thoughtful thrash threshold thrill
thrive throne thrust tickle tidy tight tilt timid tissue tolerate toll torment torture
toss tract tradition tragic trait tram tranquil transaction transcend transfer transform
transient transistor transition transmit transparent transplant transport transverse
trauma treasure treaty tremendous trench trend trial tribe tribute trick trigger trim
triumph trivial troop tropical trouble truce trumpet trunk trust tuition tumble turbulent
tutor twist typical tyranny ultimate unanimous uncover underestimate undergo underlying
undermine undertake undo uniform unify unique unite universal unveil upgrade uphold upset
urban urge urgent utilize utter vacant vacuum vague vain valid vanish vanity vapor
variable vary vast vehicle veil velocity vend venture verbal verdict verge verify
versatile verse version vertical vessel veteran veto viable vibrate vice vicious
vigorous violate violence virtual virtue visible vision visual vital vivid vocabulary
vocal vogue void volatile volume voluntary vote vulgar vulnerable wage waken wander
warehouse warfare warrant wary weary weave weird welfare whereas whereby wholesale
wholesome wicked widespread wield wilderness withdraw wither withstand witness witty
worship worthwhile wrap wreck wrestle wretched wrinkle yield zeal zone
"""


def split_tiers(text: str, tiers: list[int]) -> list[list[str]]:
    """把词串按顺序尽量均匀切分为若干档。"""
    words: list[str] = []
    seen: set[str] = set()
    for token in text.replace("\n", " ").split():
        w = token.strip().lower()
        # 只保留纯英文词（允许连字符/撇号）
        if not w or not all(ch.isalpha() or ch in "-'" for ch in w):
            continue
        if w in seen:
            continue
        seen.add(w)
        words.append(w)
    n = len(words)
    result: list[list[str]] = []
    start = 0
    for i, _ in enumerate(tiers):
        remaining_tiers = len(tiers) - i
        end = n if i == len(tiers) - 1 else start + max(1, round((n - start) / remaining_tiers))
        result.append(words[start:end])
        start = end
    return result


def build() -> int:
    rows: dict[str, tuple[int, int]] = {}

    # 四级词：5 / 4 / 3 星（六级同档或高一档）
    l4_tiers = split_tiers(LEVEL4, [5, 4, 3])
    for stars, words in zip([5, 4, 3], l4_tiers):
        for w in words:
            rows[w] = (stars, stars)

    # 六级专属词：4 / 3 / 2 星（四级为 0，表示不在四级词表）
    l6_tiers = split_tiers(LEVEL6, [4, 3, 2])
    for stars, words in zip([4, 3, 2], l6_tiers):
        for w in words:
            if w in rows:
                # 已在四级词表中出现，提升六级星级即可
                c4, _ = rows[w]
                rows[w] = (c4, max(stars, c4))
            else:
                rows[w] = (0, stars)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["word", "cet4_star", "cet6_star"])
        for w in sorted(rows):
            c4, c6 = rows[w]
            writer.writerow([w, c4, c6])

    print(f"written {len(rows)} words -> {OUT_FILE}")
    return len(rows)


if __name__ == "__main__":
    build()
