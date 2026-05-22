#!/usr/bin/env python3
"""
Build supplementary vocabulary data using NLTK WordNet.
Generates ~8,000 additional entries to reach 10,000 total.
"""
import re, sys
from nltk.corpus import wordnet as wn

POS_MAP = {'n': 'Noun', 'v': 'Verb', 'a': 'Adj', 's': 'Adj', 'r': 'Adv'}

def get_entry(word, preferred_pos=None):
    """Get best vocabulary entry for a word using WordNet."""
    synsets = wn.synsets(word.lower().replace(' ', '_'))
    if not synsets:
        return None
    # Pick preferred POS synset, else first
    syn = synsets[0]
    if preferred_pos:
        for s in synsets:
            if s.pos() == preferred_pos:
                syn = s
                break
    pos = POS_MAP.get(syn.pos(), 'Noun')
    definition = syn.definition().capitalize()
    if not definition.endswith('.'):
        definition += '.'
    # Example sentence
    examples = syn.examples()
    if examples:
        ex = examples[0].strip()
        if not ex.endswith('.'):
            ex += '.'
        ex_str = f'"{ex.capitalize()}"'
    else:
        ex_str = f'"{word.capitalize()} is commonly used in professional contexts."'
    # Synonyms from lemmas
    lemmas = syn.lemmas()
    syns = list(dict.fromkeys(
        l.name().replace('_', ' ').title()
        for l in lemmas
        if l.name().lower() != word.lower()
    ))[:3]
    if not syns:
        hypers = syn.hypernyms()
        if hypers:
            syns = [hypers[0].lemmas()[0].name().replace('_',' ').title()]
    syns_str = ', '.join(syns) if syns else 'Similar, Equivalent'
    # Antonyms
    ants = []
    for l in lemmas[:3]:
        for ant in l.antonyms():
            ants.append(ant.name().replace('_', ' ').title())
    ants_str = ', '.join(list(dict.fromkeys(ants))[:2]) if ants else 'Opposite, Contrary'
    return (word.capitalize(), pos, definition, ex_str, syns_str, ants_str)

def safe_entry(word, preferred_pos=None, fallback_def='', fallback_ex='', fallback_syn='', fallback_ant=''):
    e = get_entry(word, preferred_pos)
    if e:
        return e
    return (word.capitalize(), POS_MAP.get(preferred_pos, 'Noun'),
            fallback_def or f'Relating to or characteristic of {word}.',
            fallback_ex or f'"{word.capitalize()} is essential in professional settings."',
            fallback_syn or 'Associated, Related', fallback_ant or 'Unrelated, Contrary')

# ─── WORD LISTS BY CATEGORY ────────────────────────────────────────────────

TIER1_EXTRA_VERBS = [
    'abandon','absorb','accelerate','accept','accomplish','accumulate','acquire',
    'adapt','add','address','adopt','advance','advise','affect','afford','agree',
    'allow','analyze','announce','anticipate','apply','approach','approve',
    'argue','arrange','assist','associate','assume','attempt','attend','attract',
    'avoid','balance','base','bear','belong','break','bring','build','calculate',
    'capture','carry','cause','change','choose','clarify','collect','compare',
    'compete','complete','concern','connect','consider','contain','continue',
    'contribute','control','convince','copy','correct','count','create','decide',
    'define','delay','deliver','demand','depend','describe','design','develop',
    'discover','discuss','distribute','divide','drop','earn','edit','emphasize',
    'enable','encourage','ensure','establish','evaluate','examine','exchange',
    'expand','explain','express','extend','facilitate','find','form','gain',
    'generate','give','grow','guide','handle','help','identify','implement',
    'improve','include','increase','influence','install','integrate','introduce',
    'involve','issue','join','keep','learn','listen','manage','measure','modify',
    'monitor','motivate','move','observe','obtain','offer','operate','organize',
    'overcome','plan','prepare','present','prevent','produce','promote','provide',
    'qualify','raise','reach','realize','receive','recommend','record','reduce',
    'reflect','relate','replace','report','represent','require','respond','review',
    'satisfy','secure','select','share','solve','submit','suggest','support',
    'test','transfer','update','use','validate','verify','collaborate','delegate',
    'negotiate','prioritize','communicate','coordinate','demonstrate','determine',
    'evaluate','execute','forecast','generate','implement','integrate','leverage',
    'optimize','research','strategize','transform','understand','utilize',
    'withdraw','yield','aggregate','allocate','articulate','calibrate','configure',
    'consolidate','customize','deploy','document','draft','execute','filter',
    'format','initiate','iterate','launch','migrate','onboard','parse','prototype',
    'refactor','scale','schedule','standardize','streamline','supervise','trace',
    'troubleshoot','upgrade','version','visualize'
]

TIER1_EXTRA_ADJ = [
    'abstract','accurate','active','actual','additional','adequate','advanced',
    'affordable','aggressive','ambitious','ancient','annual','apparent','appropriate',
    'approximate','automatic','available','average','basic','beneficial','broad',
    'capable','careful','certain','clear','close','common','competitive','complete',
    'complex','comprehensive','concrete','consistent','continuous','convenient',
    'correct','critical','crucial','current','daily','detailed','different',
    'difficult','direct','diverse','dominant','dynamic','early','easy','effective',
    'efficient','emotional','essential','evident','excessive','exclusive','extensive',
    'external','extra','fair','familiar','fast','final','flexible','formal',
    'frequent','full','functional','fundamental','general','global','gradual',
    'growing','healthy','heavy','helpful','historical','ideal','immediate',
    'important','independent','individual','informal','inherent','initial',
    'innovative','intensive','interactive','internal','key','large','late',
    'logical','long','major','meaningful','minimal','modern','natural','necessary',
    'neutral','normal','numerous','objective','obvious','official','optimal',
    'original','partial','permanent','personal','physical','popular','positive',
    'practical','precise','primary','prior','productive','qualified','rapid',
    'real','reasonable','regular','relevant','reliable','remote','required',
    'responsible','robust','safe','significant','simple','smart','social',
    'specific','stable','standard','strategic','strong','structured','substantial',
    'suitable','tactical','technical','temporary','typical','ultimate','unique',
    'universal','valid','valuable','variable','virtual','visible','wide',
    'worldwide','written','annual','bilateral','comprehensive','decisive',
    'equitable','feasible','gradual','hierarchical','impartial','incremental',
    'integrated','lateral','mutual','objective','parallel','periodic',
    'qualitative','quantitative','recursive','scalable','sequential','systematic',
    'tangible','transparent','uniform','viable','volatile','horizontal',
    'vertical','minimal','maximal','linear','circular','bilateral'
]

TIER1_EXTRA_NOUNS = [
    'ability','account','action','activity','advantage','age','agreement','area',
    'argument','aspect','asset','audience','background','barrier','benefit',
    'budget','capability','category','challenge','change','channel','choice',
    'client','code','comment','community','company','comparison','concept',
    'concern','context','contract','contribution','cost','culture','customer',
    'cycle','database','deadline','decision','demand','direction','document',
    'duty','economy','element','employee','environment','error','evidence',
    'example','experience','factor','feature','feedback','file','focus','form',
    'function','future','gap','goal','group','growth','guide','impact','index',
    'influence','information','input','interface','issue','item','knowledge',
    'language','layer','level','limitation','link','list','location','logic',
    'market','material','method','model','module','network','note','objective',
    'option','output','pattern','permission','policy','potential','practice',
    'problem','process','product','profile','project','property','proposal',
    'protocol','quality','question','range','rate','region','release','report',
    'request','requirement','resource','response','result','revenue','review',
    'role','rule','schedule','scope','sector','service','session','setting',
    'situation','source','standard','status','step','strategy','structure',
    'subject','system','target','task','team','topic','transaction','transition',
    'type','update','value','variable','version','workflow','workload','ability',
    'capacity','competency','criterion','deadline','emphasis','foundation',
    'governance','hypothesis','inference','justification','leverage','milestone',
    'narrative','paradigm','perspective','qualification','roadmap','stakeholder',
    'threshold','undertaking','validation','workstream'
]

TIER1_EXTRA_TIME = [
    'afternoon','annually','approximate','beforehand','biannual','biweekly',
    'calendar','century','chronological','clockwise','concurrent','consecutive',
    'current','cycle','decade','delay','duration','era','eventual','fixed',
    'forecast','forthcoming','frequent','future','generation','historic',
    'immediate','interval','late','momentary','monthly','occasional','ongoing',
    'overdue','pace','periodic','permanent','phase','preceding','preliminary',
    'prior','quarterly','recent','recurring','remainder','scheduled','sequential',
    'simultaneous','subsequent','sudden','temporary','timeline','timely',
    'transition','trend','upcoming','urgent','variable','weekly','yearly',
    'zero','elapsed','milestone','checkpoint','retrospective','prospective',
    'instantaneous','perennial','transient','ephemeral','perpetual','cyclical',
    'sporadic','continuous','intermittent','sustained','momentous','fleeting',
    'prolonged','abbreviated','extended','compressed','accelerated','deferred',
    'postponed','advanced','immediate','eventual','gradual','rapid','swift',
    'delayed','timeless','contemporary','vintage','obsolete','modern',
    'ancient','medieval','prehistoric','postwar','prewar','interim'
]

TIER1_EXTRA_EMOTIONS = [
    'agitated','alarmed','alienated','amused','annoyed','anxious','apathetic',
    'apprehensive','arrogant','ashamed','astonished','bewildered','bitter',
    'bored','brave','calm','cautious','cheerful','composed','concerned',
    'confident','confused','content','curious','delighted','depressed',
    'determined','disappointed','discouraged','disgusted','distressed','doubtful',
    'eager','embarrassed','empathetic','enthusiastic','envy','excited','exhausted',
    'fearful','frustrated','grateful','grief','guilty','happy','hopeful',
    'humbled','indifferent','inferior','insecure','inspired','irritated',
    'jealous','joyful','lonely','love','melancholy','motivated','nervous',
    'nostalgic','optimistic','overwhelmed','passionate','patient','peaceful',
    'pessimistic','proud','regret','relaxed','relieved','resentful','restless',
    'sad','satisfied','scared','sensitive','shy','stressed','surprised',
    'sympathetic','tense','thankful','thrilled','timid','tired','troubled',
    'uncomfortable','uncertain','upset','worried','yearning','zeal',
    'anticipation','awe','contempt','disgust','dread','ecstasy','elation',
    'embarrassment','envy','euphoria','fury','hatred','horror','hysteria',
    'indignation','infatuation','insecurity','longing','misery','panic',
    'paranoia','pity','rage','remorse','serenity','shame','sorrow','spite',
    'sympathy','terror','torment','tranquility','unease','vulnerability',
    'wonder','wrath','yearning','zest','affection','admiration','compassion',
    'courage','curiosity','delight','enthusiasm','gratitude','hope','humility',
    'inspiration','kindness','loyalty','mindfulness','perseverance','resilience',
    'self-control','trust','understanding','wisdom','acceptance','contentment',
    'forgiveness','generosity','integrity','patience','sincerity','warmth'
]

TIER1_EXTRA_SOCIAL = [
    'absolutely','actually','admittedly','agreed','all right','allow me',
    'as a matter of fact','as far as I know','as I was saying','at any rate',
    'believe it or not','best regards','by the way','care to join us',
    'certainly','come again','could you clarify','definitely','do you follow',
    'do you mind','excuse me','fair enough','feel free','follow up',
    'for what it is worth','frankly speaking','get back to you','good call',
    'great idea','hang on','have a good one','how can I help','I appreciate it',
    'I beg your pardon','I believe','I follow you','I get your point',
    'I hear you','I look forward to','I stand corrected','I understand',
    'I would say','if I may','in other words','indeed','is that right',
    'it depends','just to clarify','kindly note','let me check','let me know',
    'likewise','many thanks','may I ask','mind if I','much appreciated',
    'my apologies','my pleasure','naturally','no problem','of course',
    'on second thought','on that note','once again','pardon me','please go ahead',
    'pleased to meet you','right away','see what you mean','so to speak',
    'sounds good','speaking of which','take note','take your time','thank you',
    'that being said','that is correct','to be clear','to be honest',
    'to be precise','to be sure','to clarify','to confirm','to elaborate',
    'to follow up','to put it simply','to summarize','touch base','well said',
    'with all due respect','with respect to','with that said','would you agree',
    'you are welcome','you make a good point','your thoughts','zero in on'
]

TIER1_EXTRA_CONNECTORS = [
    'accordingly','additionally','after all','albeit','although','apart from',
    'as a consequence','as a result','as long as','as opposed to','as though',
    'as well as','aside from','at first','at last','at least','at the same time',
    'because of','besides','both','by contrast','by means of','contrary to',
    'conversely','coupled with','despite','due to','either','equally',
    'even if','even so','except','except for','far from','finally','first',
    'for example','for instance','for that reason','for the most part',
    'from now on','given that','granted','hence','however','in addition',
    'in any case','in brief','in conclusion','in contrast','in detail',
    'in essence','in fact','in general','in light of','in order that',
    'in order to','in particular','in short','in spite of','in sum',
    'in that case','in the end','in the meantime','in turn','indeed',
    'instead','likewise','meanwhile','moreover','namely','neither','nevertheless',
    'nonetheless','notably','not only','not to mention','now that',
    'on account of','on condition that','on the contrary','on the other hand',
    'on the whole','once','otherwise','overall','owing to','provided that',
    'rather','regardless','significantly','simultaneously','since','so that',
    'still','subsequently','such as','that is','thereafter','therefore',
    'though','thus','to conclude','to illustrate','to summarize','together with',
    'under these circumstances','unless','until','upon','what is more',
    'whereas','whereby','whether','which means','while','with regard to',
    'without','yet','above all','after that','all in all','as a whole'
]

# ── TIER 2 WORD LISTS ──────────────────────────────────────────────────────

TIER2_BIZ = [
    'accountability','acumen','acquisition','adaptability','agenda','alignment',
    'allocation','appraisal','approval','arbitration','assessment','asset',
    'attrition','audit','autonomy','backlog','bandwidth','benchmark','board',
    'bottleneck','branding','budget','bureaucracy','buyout','capacity',
    'capital','cascade','catalyst','champion','charter','coaching','cohesion',
    'commitment','competency','compliance','consensus','consolidation',
    'contingency','contractor','core competency','corporate','cost center',
    'cross-functional','dashboard','deadline','decentralize','delegation',
    'deliverable','deployment','directive','disrupt','diversification',
    'downsizing','due diligence','efficiency','empowerment','engagement',
    'enterprise','entrepreneurship','escalation','ethics','execution',
    'exit strategy','expansion','feasibility','fiscal','forecast','framework',
    'globalization','governance','growth','hierarchy','implementation',
    'incentive','initiative','innovation','integration','inventory','invoice',
    'key performance indicator','lean','liability','logistics','mandate',
    'market share','matrix','merger','metrics','milestone','mission',
    'mitigation','mobilize','networking','objective','onboarding','organic',
    'organizational','outsourcing','overhead','ownership','partnership',
    'performance','pipeline','pivot','portfolio','positioning','profitability',
    'projection','prototype','quarterly','redundancy','reporting','retention',
    'revenue','roadmap','scalability','scenario','shareholder','silo',
    'stakeholder','startup','strategy','succession','supply chain','synergy',
    'talent','target','timeline','transformation','transparency','turnaround',
    'valuation','venture','vision','workflow','workforce','accountability',
    'agility','alignment','benchmarking','business development','capability',
    'change management','competitive advantage','core business','cost reduction',
    'customer experience','data-driven','digital transformation','disruptive',
    'executive','go-to-market','headcount','high-performance','human capital',
    'intellectual property','key account','leadership','long-term','market entry',
    'measurable','net promoter score','operational excellence','optimization',
    'outcome','performance review','process improvement','productivity','profit',
    'reengineering','resource planning','restructuring','return on investment',
    'revenue growth','risk management','short-term','span of control',
    'team building','total cost','unit economics','value chain','value creation',
    'vertical integration','winning','zero-based budgeting','cross-selling',
    'upselling','customer retention','lifetime value','gross margin',
    'operating model','business model','platform','ecosystem','partnership',
    'capability building','organization design','talent management'
]

TIER2_FIN = [
    'accrual','amortization','annuity','appreciation','arbitrage','asset',
    'balance sheet','bankruptcy','bearer','bond','breakeven','broker',
    'capital gain','capital structure','cash flow','collateral','commodity',
    'compound interest','convertible','corporate finance','cost of capital',
    'coupon','credit','credit risk','currency','debenture','debt','default',
    'deflation','depreciation','derivative','discount','dividend','downgrade',
    'earnings','economic cycle','economic growth','equity','exchange rate',
    'expense','exposure','financial statement','fiscal policy','fixed asset',
    'foreign exchange','forward contract','futures','gross domestic product',
    'hedge','illiquid','income statement','inflation','insolvency','interest',
    'investment','investment grade','IPO','issuer','leverage','liability',
    'liquidation','liquidity','loan','margin','market capitalization',
    'maturity','monetary policy','mortgage','mutual fund','net present value',
    'nominal value','obligation','operating expenses','opportunity cost',
    'option','overhead','par value','payable','portfolio','premium',
    'present value','price-to-earnings','principal','profit','provision',
    'quantitative easing','rate of return','receivable','redemption','refinancing',
    'regulatory capital','reserve','restructuring','return','revenue',
    'risk-adjusted','risk premium','securities','shareholder value','short selling',
    'solvency','spread','stock','subsidy','surplus','swap','taxation',
    'total return','trade deficit','trading','treasury','underwriting',
    'valuation','variable cost','venture capital','volatility','working capital',
    'write-off','yield','zero coupon','accounts payable','accounts receivable',
    'asset allocation','balance of payments','bear market','beta','bull market',
    'capital expenditure','cash equivalents','credit facility','currency risk',
    'debt service','demand curve','economic indicator','equity financing',
    'financial leverage','fixed cost','free cash flow','gross profit',
    'hedging strategy','income tax','interest rate risk','internal rate of return',
    'investment portfolio','liquidity ratio','market risk','net income',
    'operating cash flow','operating leverage','portfolio diversification',
    'price elasticity','profit margin','return on assets','return on equity',
    'risk tolerance','revenue stream','tax liability','time value of money',
    'total assets','trade surplus','undervalued','value at risk','working capital'
]

TIER2_COMM = [
    'agenda','alignment','annotation','articulate','assertion','audience',
    'briefing','channel','clarity','collaboration','concise','context',
    'correspondence','critique','debrief','dialogue','discourse','disseminate',
    'documentation','eloquence','empathy','emphasis','engagement','enumeration',
    'escalation','executive summary','explicit','exposition','feedback',
    'formulate','framing','impact','implicit','inform','inquiry','interaction',
    'interpretation','introduction','jargon','justification','key message',
    'language','liaison','listening','memo','messaging','minutes','narrative',
    'negotiation','networking','note-taking','objective','oral','outline',
    'panel','paraphrase','pitch','persuasion','point of view','presentation',
    'proofread','proposal','public speaking','question','questioning','rapport',
    'readability','recipient','report','rhetoric','sign-off','stakeholder',
    'structure','subject','summarize','talking points','template','tone',
    'topic sentence','transition','verbal','visual aid','vocabulary','written',
    'active listening','assertion','body language','brainstorming','call to action',
    'communication strategy','conflict resolution','constructive feedback',
    'cross-cultural','cultural sensitivity','debate','deductive reasoning',
    'effective communication','executive presence','facilitation','follow-up',
    'impactful','inductive reasoning','information sharing','key takeaway',
    'listening skills','message delivery','minute-taking','nonverbal',
    'open-ended question','overarching theme','pitch deck','plain language',
    'press release','proactive communication','professional tone','public affairs',
    'questioning technique','rhetorical device','situation analysis',
    'soft skills','storyboard','storytelling','two-way communication',
    'value proposition','verbal fluency','white paper','workshop facilitation'
]

TIER2_ANALYSIS = [
    'algorithm','analysis','analytical','assumption','baseline','benchmark',
    'bias','calculation','causation','classification','cluster','cohort',
    'comparison','conclusion','conditional','confidence interval','context',
    'correlation','critical thinking','cross-validation','data','dataset',
    'decision tree','decomposition','deduction','derivative','descriptive',
    'diagnostic','distribution','empirical','evaluation','evidence','experiment',
    'exploratory','extrapolation','factor','finding','framework','frequency',
    'gap analysis','generalization','graph','heuristic','hierarchy','histogram',
    'hypothesis','implication','indicator','inference','insight','interpretation',
    'iteration','justification','key driver','logic','measure','median',
    'method','metric','mode','model','normalization','null hypothesis',
    'observation','outlier','parameter','pattern','population','predictive',
    'probability','process','projection','qualitative','quantitative','query',
    'ranking','regression','reliability','research','root cause','sample',
    'scenario analysis','scope','segmentation','sensitivity','simulation',
    'statistical','stratification','structured','synthesis','system',
    'tabulation','test','theory','trend','uncertainty','validation','variable',
    'variance','verification','visualization','abductive reasoning','abstraction',
    'analytical framework','business intelligence','causal analysis','cohort analysis',
    'comparative analysis','competitive analysis','content analysis','cost-benefit',
    'data analytics','data mining','data-driven','decision analysis','drill-down',
    'exploratory data analysis','failure analysis','feasibility analysis',
    'impact analysis','key performance indicator','logical reasoning','market analysis',
    'needs assessment','network analysis','pareto analysis','performance analysis',
    'predictive analytics','prescriptive analytics','process analysis',
    'risk analysis','root cause analysis','situational analysis','SWOT analysis',
    'systems thinking','thematic analysis','time series','trend analysis',
    'value chain analysis','what-if analysis'
]

TIER2_TECH = [
    'agile','API','application','architecture','automation','backend','bandwidth',
    'blockchain','bug','cache','chatbot','cloud','code','coding','configuration',
    'container','continuous delivery','continuous integration','cybersecurity',
    'dashboard','data','database','debugging','deployment','developer',
    'DevOps','digital','distributed','documentation','encryption','endpoint',
    'environment','firewall','framework','frontend','function','hardware',
    'infrastructure','integration','interface','latency','legacy system',
    'library','load balancing','machine learning','microservice','middleware',
    'migration','mobile','monitoring','network','node','open source','operating system',
    'optimization','orchestration','patch','pipeline','platform','plug-in',
    'programming','protocol','proxy','query','release','repository','runtime',
    'scalability','script','security','server','software','stack','testing',
    'throughput','token','uptime','user experience','version control',
    'virtual machine','vulnerability','webhook','workflow','workload',
    'artificial intelligence','big data','cloud computing','collaborative tools',
    'computer vision','continuous deployment','cross-platform','cyber threat',
    'data center','data pipeline','data science','data warehouse','deep learning',
    'digital transformation','distributed computing','domain name','edge computing',
    'enterprise software','event-driven','feature flag','functional programming',
    'high availability','incident response','information security','interoperability',
    'IT governance','knowledge base','multi-cloud','natural language processing',
    'neural network','object-oriented','penetration testing','private cloud',
    'public cloud','real-time processing','reinforcement learning','relational database',
    'remote access','service mesh','single sign-on','software architecture',
    'source code','tech stack','technical debt','test automation','user interface',
    'zero trust','access control','authentication','authorization'
]

TIER2_LEGAL = [
    'affidavit','agency','agreement','allegation','amendment','arbitration',
    'assumption','audit','authority','breach','bylaws','civil','claim',
    'clause','compliance','confidentiality','consent','contract','copyright',
    'covenant','criminal','damages','decision','deed','defense','directive',
    'disclosure','dispute','due process','duty','enforcement','equity',
    'evidence','exclusion','execution','exemption','fiduciary','force majeure',
    'forfeiture','franchise','fraud','goodwill','guarantee','indemnity',
    'injunction','intellectual property','jurisdiction','lawsuit','lease',
    'legislation','liability','license','lien','litigation','mandate',
    'mediation','negotiation','non-disclosure','obligation','ordinance',
    'patent','penalty','permit','plaintiff','precedent','prohibition',
    'proprietary','provision','proxy','ratification','regulation','remedy',
    'representation','rescission','resolution','restitution','restriction',
    'right','settlement','statute','subpoena','termination','testimony',
    'trademark','trust','violation','waiver','warranty','witness','GDPR',
    'anti-trust','breach of contract','burden of proof','class action',
    'compliance officer','conflict of interest','constructive dismissal',
    'consumer protection','contract law','corporate law','data protection',
    'due diligence','employment law','equal opportunity','estoppel','forum',
    'freedom of information','general counsel','governing law','habeas corpus',
    'implied warranty','indemnification','intellectual property rights',
    'joint venture','legal entity','legal obligation','legal precedent',
    'material breach','memorandum of understanding','non-compete',
    'notice period','personal liability','privacy policy','promissory note',
    'public policy','regulatory compliance','right of first refusal',
    'service level agreement','shareholder agreement','terms of service',
    'unjust enrichment','vicarious liability'
]

TIER2_HR = [
    'absenteeism','appraisal','attrition','benefits','bonus','calibration',
    'candidate','career development','coaching','competency','compensation',
    'compliance','contractor','culture','delegation','development plan',
    'disability','disciplinary','dismissal','diversity','downsizing','employee',
    'employer','employment','engagement','equity','evaluation','exit interview',
    'flexible working','function','grievance','hiring','HR policy','inclusion',
    'induction','interview','job description','job evaluation','key result',
    'labor law','layoff','leadership development','learning','maternity',
    'mentoring','merit','mobility','motivation','objective','offboarding',
    'onboarding','organizational design','orientation','outplacement','overtime',
    'paternity','pay equity','payroll','pension','performance management',
    'placement','policy','promotion','protected','psychological safety',
    'recruitment','redundancy','reference','resignation','retention',
    'salary','search','secondment','seniority','succession planning',
    'supervisor','talent acquisition','talent management','termination',
    'training','turnover','union','values','workforce planning','work-life balance',
    '360-degree feedback','affirmative action','behavioral interview',
    'career pathing','change management','culture fit','employee experience',
    'employer brand','executive search','flexible benefits','headhunting',
    'human capital','hybrid working','individual development plan',
    'internal mobility','job posting','knowledge transfer','labor relations',
    'learning and development','line manager','manager effectiveness',
    'occupational health','organizational culture','people analytics',
    'performance rating','professional development','recognition program',
    'remote work policy','skills gap','talent pipeline','team effectiveness',
    'total rewards','workforce analytics','workplace wellness'
]

TIER2_MKT = [
    'acquisition','advertising','affiliate','analytics','audience','awareness',
    'B2B','B2C','brand','brand equity','brief','buyer','campaign','channel',
    'click-through','client','content','conversion','copywriting','CRM',
    'customer','customer journey','demographics','differentiation','digital',
    'distribution','email marketing','engagement','funnel','go-to-market',
    'growth hacking','impressions','inbound','influencer','keyword','landing page',
    'launch','lead','lifecycle','loyalty','market research','market share',
    'marketing mix','messaging','metric','niche','offer','outbound','persona',
    'pipeline','positioning','pricing','product','promotion','prospect',
    'public relations','referral','remarketing','retention','revenue','ROI',
    'sales cycle','SEM','SEO','segment','share of voice','social media',
    'strategy','target','upsell','value proposition','viral','website','A/B testing',
    'account-based marketing','buyer persona','click funnel','competitive landscape',
    'content marketing','cost per acquisition','customer acquisition cost',
    'customer lifetime value','data-driven marketing','demand generation',
    'digital marketing','email open rate','engagement rate','event marketing',
    'growth marketing','inbound marketing','integrated marketing','key account',
    'market penetration','market positioning','marketing automation',
    'marketing budget','marketing qualified lead','multichannel','net promoter',
    'omnichannel','paid media','product-market fit','return on ad spend',
    'sales enablement','search marketing','social proof','thought leadership',
    'top of funnel','total addressable market','user acquisition','web analytics',
    'word of mouth'
]

TIER2_ACAD = [
    'abstract','academic','acknowledgment','annotate','appendix','argument',
    'bibliography','citation','claim','clause','coherence','conclusion',
    'contribution','counterargument','critique','deduction','discourse',
    'dissertation','draft','empirical','evidence','exposition','footnote',
    'formulation','framework','hypothesis','implication','induction',
    'inference','introduction','justification','literature review','method',
    'methodology','narrative','objective','outline','paraphrase','peer review',
    'plagiarism','premise','primary source','qualitative','quantitative',
    'quotation','reasoning','reference','reflection','research question',
    'review','revision','rubric','scholarly','secondary source','seminar',
    'structured','submission','summary','synthesis','term paper','theoretical',
    'thesis','topic sentence','transition','validity','variables','abstract',
    'academic discourse','academic integrity','analytical writing','annotated',
    'argument structure','body paragraph','case study','citation style',
    'close reading','cohesive writing','conceptual framework','critical analysis',
    'critical thinking','cross-referencing','data analysis','descriptive writing',
    'discursive essay','essay structure','evidence-based','expository writing',
    'figure of speech','genre convention','graduate thesis','hedging language',
    'intellectual argument','journal article','knowledge synthesis',
    'literature gap','logical progression','manuscript','peer-reviewed',
    'persuasive writing','primary research','reflective writing','research design',
    'research gap','research methodology','scholarly argument','secondary research',
    'source evaluation','theoretical framework','writing conventions'
]

# ── TIER 3 WORD LISTS ──────────────────────────────────────────────────────

TIER3_HEALTH = [
    'abdominal','abscess','acute','addiction','adipose','adverse effect',
    'allergy','ambulatory','anatomy','anemia','anesthesia','antibiotic',
    'antibody','antigen','anxiety disorder','aorta','artery','asthma',
    'atrial','autoimmune','benign','biopsy','blood pressure','bronchitis',
    'cardiac','cardiology','cardiovascular','catheter','chronic','circulatory',
    'clinical','cognitive','complication','congenital','contagious','coronary',
    'CT scan','cytology','defibrillator','dehydration','dermatology','diabetes',
    'diagnosis','dialysis','diastolic','diet','disorder','dosage','dyspnea',
    'edema','electrocardiogram','emergency','endocrine','endoscopy','enzyme',
    'epidemic','evidence-based medicine','fever','fracture','gastrology',
    'genetics','geriatrics','glucose','gynecology','hematology','hemorrhage',
    'hepatitis','hormone','hypertension','hypoglycemia','immune system',
    'immunology','infection','inflammation','insulin','intensive care',
    'intervention','ischemia','IV','laboratory','lesion','malignant',
    'mammogram','medication','metabolism','mortality','MRI','neurology',
    'neuropathy','nursing','obesity','oncology','ophthalmology','orthopedic',
    'osteoporosis','palliative','pandemic','pathology','pediatrics','pharmacy',
    'physiology','platelet','pneumonia','prognosis','prophylaxis','psychiatry',
    'pulmonary','radiology','rehabilitation','relapse','remission','renal',
    'respiratory','rheumatology','sepsis','serology','sterilization','stroke',
    'surgery','symptom','syndrome','systolic','therapy','tissue','toxicology',
    'transplant','trauma','triage','tumor','ultrasound','urology','vaccine',
    'vascular','virus','vital signs','white blood cell','x-ray','cardiopulmonary',
    'clinical trial','comorbidity','contraindication','echocardiogram',
    'electroencephalogram','epidemiology','functional medicine','gene therapy',
    'genomics','hemoglobin','homeostasis','hospice care','iatrogenic',
    'immunodeficiency','informed consent','integrative medicine','intravenous',
    'lymphatic','medical ethics','mental health','minimally invasive',
    'morbidity','multidisciplinary','noninvasive','nutritional deficiency',
    'pain management','patient outcome','personal protective equipment',
    'pharmacokinetics','preventive care','primary care','prosthetics',
    'psychiatric disorder','public health','quality of life','regenerative medicine',
    'secondary care','specialist','stem cell','surgical intervention',
    'telehealth','tertiary care','therapeutic','treatment protocol',
    'vital statistics','wound care'
]

TIER3_SCI = [
    'acceleration','acid','activation energy','adiabatic','alloy','amino acid',
    'amplitude','analog','anatomy','antimatter','atom','atomic','base',
    'biochemistry','biophysics','calculus','catalyst','cell division','chemical',
    'chemistry','circuit','combustion','compound','compression','conductivity',
    'conservation','constant','convection','cosmology','covalent','current',
    'dark matter','decay','density','derivative','diffraction','diffusion',
    'displacement','dynamics','ecosystem','elastic','electrochemistry',
    'electrode','electrolysis','electromagnetism','electron','element','energy',
    'entropy','equilibrium','evolution','experiment','exponent','field',
    'fluid dynamics','force','fossil','frequency','friction','fusion','galaxy',
    'gene','genome','geology','gravitation','greenhouse gas','half-life',
    'heat','hydraulics','hypothesis','integral','ion','ionization','isotope',
    'kinetics','laboratory','light','magnetic field','mass','matter','mechanics',
    'metabolism','microscopy','momentum','molecule','mutation','nanotechnology',
    'neutron','nuclear','nucleus','optics','orbit','organic chemistry','osmosis',
    'oxidation','particle','periodic table','photosynthesis','physics','plasma',
    'polymer','potential','pressure','protein','proton','quantum','radiation',
    'reaction','refraction','relativity','resistance','resonance','semiconductor',
    'simulation','solar','solubility','spectroscopy','thermodynamics','topology',
    'torque','transistor','turbulence','ultraviolet','vacuum','velocity','vibration',
    'viscosity','voltage','wave','wavelength','work','ablation','absorption',
    'aerodynamics','astrophysics','biochemical','biomechanics','biotechnology',
    'carbon cycle','cellular respiration','centrifugal','chemical bonding',
    'chromatography','condensation','crystallography','cytogenetics','deceleration',
    'electromagnetic spectrum','electron microscope','empirical formula',
    'endothermic','exothermic','fermentation','fission','fluid mechanics',
    'free energy','genomics','geophysics','hydrology','inorganic chemistry',
    'ionic bonding','kinetic energy','laser','luminescence','magnetism',
    'mass spectrometry','mechanical engineering','metallurgy','mineralogy',
    'molecular biology','nanomaterial','nuclear fission','nuclear fusion',
    'oceanography','organic synthesis','paleontology','photochemistry','polar',
    'potential energy','quantitative analysis','quantum mechanics','radioactivity',
    'renewable energy','seismology','solar energy','spectral analysis',
    'stoichiometry','subatomic particle','superconductor','surface tension',
    'thermal energy','thermochemistry','ultrasound imaging','wave mechanics'
]

TIER3_IT = [
    'abstraction','access control','agile methodology','API gateway','application',
    'architecture','array','asynchronous','authentication','authorization',
    'automated testing','backend','binary','blockchain','boolean','branching',
    'build','cache','callback','CI/CD','class','client-server','cloud native',
    'cluster','code review','codebase','compiler','component','concurrency',
    'containerization','continuous delivery','CRUD','data model','data structure',
    'debugging','dependency','deployment pipeline','design pattern','DevSecOps',
    'distributed system','Docker','domain','encapsulation','endpoint','event loop',
    'exception','failover','feature branch','framework','function','garbage collection',
    'Git','GraphQL','hash','heap','HTTP','idempotent','inheritance',
    'integration test','interface','JSON','Kubernetes','latency','library',
    'load balancer','logging','loop','metadata','microservice','middleware',
    'migration','module','monolith','namespace','network topology','NoSQL',
    'object','OOP','open source','orchestration','package','pagination',
    'parallelism','payload','performance testing','polymorphism','port',
    'POST','primary key','programming language','protocol','pull request',
    'queue','rate limiting','recursion','refactoring','registry','REST',
    'rollback','routing','runtime','schema','SDK','serverless','session',
    'sharding','singleton','socket','sprint','SQL','stack','stateless',
    'streaming','swagger','synchronous','tech debt','thread','timeout','TLS',
    'token','transaction','unit test','UX','variable','versioning','webhook',
    'zero downtime','A/B testing','access token','agile sprint','API documentation',
    'application security','artificial neural network','automated deployment',
    'back-end service','behavioral testing','binary search','business logic',
    'byte code','cache invalidation','capability planning','cloud architecture',
    'command line','compliance automation','computer network','concurrency control',
    'configuration management','container registry','content delivery network',
    'continuous monitoring','cookie','cross-site scripting','data encryption',
    'data flow','data governance','data integrity','data lake','data modeling',
    'data quality','database index','database migration','dead letter queue',
    'deployment strategy','developer experience','distributed database',
    'distributed tracing','domain model','edge case','elastic search',
    'enterprise architecture','event sourcing','exception handling',
    'function-as-a-service','fuzzy testing','global variable','heap allocation',
    'high availability','idempotency','immutable infrastructure','incremental build',
    'infrastructure as code','input validation','integration layer','interface design',
    'IT asset management','job scheduling','key-value store','load testing',
    'log aggregation','log management','low-code','machine learning pipeline',
    'memory leak','message broker','message queue','microservices architecture',
    'model training','multi-threading','observability','on-premises','parallel processing',
    'platform engineering','polyglot persistence','positive testing','private cloud',
    'process management','production environment','programmatic interface',
    'protocol buffer','public API','query optimization','queue management',
    'reactive programming','real-time analytics','redundancy planning',
    'regression testing','relational model','release management','remote procedure call',
    'resource allocation','reverse proxy','risk modeling','role-based access',
    'scalable architecture','security audit','service discovery','service mesh',
    'session management','site reliability','software testing','source control',
    'specification','SQL injection','static analysis','storage optimization',
    'stress testing','system design','system integration','technical specification',
    'test coverage','test-driven development','three-tier architecture',
    'transaction management','transfer protocol','UI component','unit testing',
    'user authentication','user story','vendor lock-in','virtual network',
    'web application','web scraping','webhook integration'
]

TIER3_LAW = [
    'acquittal','actionable','adjudication','administrative law','admissibility',
    'adoption','adversarial','advocacy','affirmative defense','aggravated',
    'alibi','allegation','appeal','appellant','appellate court','arraignment',
    'arrest warrant','assignment','assumption of risk','attachment','attorney',
    'burden of proof','capital offense','case law','causation','certiorari',
    'civil rights','class action','clemency','closing argument','codified',
    'coercion','commercial law','common law','comparative negligence','contempt',
    'contributory negligence','conviction','cross-examination','custody',
    'damages','declaratory judgment','defendant','deposition','detention',
    'direct examination','discovery','dismissal','doctrine','double jeopardy',
    'due process','duty of care','easement','eminent domain','enjoin',
    'equal protection','equity','estoppel','evidence','exclusionary rule',
    'expert witness','extradition','factual basis','felony','fiduciary duty',
    'forum selection','fraud','grand jury','habeas corpus','hearsay','immunity',
    'impeachment','in camera','indictment','injunction','inquest','intent',
    'interim order','interlocutory','joinder','judicial review','jurisdiction',
    'jury','justice','laches','law of contract','lawsuit','legal brief',
    'legal capacity','legal counsel','legal precedent','legal remedy',
    'legislative intent','lien','litigation hold','malice','mens rea',
    'misdemeanor','moot','motion','negligence','non-suit','notice',
    'objection','opening statement','oral argument','parole','party',
    'penal code','per se','perjury','plaintiff','plea bargain','police power',
    'power of attorney','prejudice','preponderance','privilege','probation',
    'procedural law','prosecution','public defender','punitive damages',
    'quasi-judicial','recuse','relief','remand','res judicata','restitution',
    'retainer','sentence','sovereign immunity','standing','statute of limitations',
    'strict liability','subpoena duces tecum','substantive law','summary judgment',
    'supremacy clause','temporary restraining order','testimony','tort',
    'tortfeasor','trial court','ultra vires','unconscionable','unilateral',
    'venue','verdict','vicarious liability','voir dire','writ'
]

TIER3_ENV = [
    'acid rain','adaptation','afforestation','agro-ecology','air quality',
    'alternative energy','aquifer','atmosphere','biodiversity','bioenergy',
    'biome','biosphere','carbon capture','carbon credit','carbon emissions',
    'carbon footprint','carbon neutral','carbon sequestration','carbon tax',
    'climate adaptation','climate change','climate crisis','climate policy',
    'CO2','conservation','coral reef','deforestation','desertification',
    'ecological','ecosystem','ecosystem services','emissions trading',
    'endangered species','energy audit','energy efficiency','environmental',
    'environmental impact','estuary','eutrophication','fossil fuel',
    'geothermal','glacier','green building','green economy','greenhouse',
    'groundwater','habitat','hazardous waste','hydrological','industrial waste',
    'invasive species','land use','lifecycle assessment','marine conservation',
    'methane','microplastic','mitigation','nature-based solutions','net zero',
    'nitrogen cycle','ocean acidification','ozone','permafrost','photovoltaic',
    'phytoremediation','pollution','recyclability','recycling','reforestation',
    'renewable energy','resilience','restoration','rewilding','sea level rise',
    'soil degradation','solar panel','species extinction','sustainability',
    'sustainable agriculture','sustainable development goals','thermal pollution',
    'tipping point','toxic waste','urban heat island','waste management',
    'water cycle','water scarcity','wetland','wildlife corridor','wind energy',
    'zero waste','agroforestry','air pollution','biocapacity','biocentrism',
    'carbon accounting','carbon budget','carbon cycle','carbon dioxide removal',
    'circular economy','clean energy','clean technology','climate finance',
    'climate governance','climate justice','climate modeling','climate resilience',
    'coastline erosion','community ecology','ecological footprint','ecological network',
    'energy transition','environmental audit','environmental compliance',
    'environmental governance','environmental policy','environmental risk',
    'environmental stewardship','fisheries management','food security',
    'freshwater','green infrastructure','green investment','green technology',
    'habitat fragmentation','hazard mapping','integrated water management',
    'life-cycle analysis','low-carbon economy','mass extinction','natural capital',
    'natural resource management','nitrogen fixation','Paris Agreement',
    'planetary boundaries','pollution control','population ecology',
    'renewable portfolio','resource efficiency','rewilding initiative',
    'sand dune stabilization','soil carbon','solar radiation','sustainable forestry',
    'sustainable transport','urban biodiversity','urban ecology',
    'vegetation restoration','voluntary carbon market','water governance',
    'watershed management','wildlife management'
]

TIER3_EDU = [
    'academic calendar','academic integrity','accreditation','achievement gap',
    'active learning','adaptive learning','adult education','affective learning',
    'andragogy','apprenticeship','assessment','asynchronous learning',
    'attention span','behavioral objective','blended learning','bloom taxonomy',
    'career guidance','classroom management','cognitive development','cohort',
    'collaborative learning','competency-based','comprehension','constructivism',
    'co-teaching','counseling','course design','critical pedagogy','curriculum',
    'depth of knowledge','differentiated instruction','digital literacy',
    'discovery learning','distance learning','doctoral','e-learning','educational',
    'educational equity','educational psychology','educational technology',
    'elementary','embedded assessment','emotional intelligence','empirical',
    'employability','engagement','enrollment','experiential learning','faculty',
    'feedback loop','flipped classroom','formal assessment','formative assessment',
    'gap analysis','gifted education','grade','graduate','graduation rate',
    'graphic organizer','guided inquiry','higher education','homework','hybrid',
    'immersive learning','inclusive education','independent learning','individualized',
    'informal learning','inquiry-based','institution','instructional design',
    'integrated curriculum','interdisciplinary','intrinsic motivation','kinesthetic',
    'learning analytics','learning disability','learning management system',
    'learning objective','learning outcome','learning style','lecture','lesson plan',
    'literacy','metacognition','mentoring','module','motivation','multilingual',
    'open educational resources','outcome-based','pedagogy','peer assessment',
    'personalized learning','portfolio assessment','post-secondary','prior knowledge',
    'problem-based learning','professional development','proficiency','project-based',
    'reading comprehension','recall','remediation','rubric','scaffolding','secondary',
    'self-directed learning','self-efficacy','simulation','social-emotional',
    'STEM','student-centered','study skills','summative assessment','synchronous',
    'taxonomy','teacher effectiveness','teaching strategy','test-taking',
    'transferable skills','tutorial','universal design','undergraduate','virtual classroom'
]

TIER3_ARTS = [
    'abstract art','aesthetics','allegory','animation','anthology','architecture',
    'archetype','aria','art criticism','art direction','artifact','artist',
    'artistic vision','artistry','atonal','attribution','avant-garde','ballet',
    'baroque','biopic','blogosphere','broadcasting','brushwork','caricature',
    'casting','choreography','cinema','cinematography','classical','collage',
    'commentary','composition','conductor','contemporary art','costume design',
    'craft','creative process','cubism','cultural heritage','cultural identity',
    'cultural narrative','curation','dance','design thinking','dialogue',
    'digital art','documentary','dramaturgy','editorial','encore','ensemble',
    'exhibition','expressionism','fable','fashion','fiction','film festival',
    'fine art','folklore','fresco','genre','graphic design','graphic novel',
    'iconography','illustration','imagery','improv','installation art',
    'interpretive','journalism','landscape','libretto','literary device',
    'literary fiction','live performance','lyric','media literacy',
    'memoir','metaphor','minimalism','motif','multimedia','museum',
    'music theory','narrative','newsroom','nonfiction','novella','obituary',
    'opera','oral tradition','orchestra','palette','parody','patronage',
    'performance art','photography','playlist','podcast','poetry','portraiture',
    'post-modernism','print media','printmaking','production','propaganda',
    'public art','realism','renaissance','reportage','representation',
    'romanticism','satire','sculpture','set design','short story','sketch',
    'social commentary','soundtrack','stage direction','still life',
    'storytelling','streaming','style','surrealism','symbolism','television',
    'theatre','tone','tragedy','typography','visual art','visual storytelling',
    'voice','watercolor','writing style'
]

TIER3_SUPPLY = [
    'aggregate planning','backorder','bar code','batch processing','bill of lading',
    'bill of materials','bonded warehouse','bottleneck','bulk shipping','capacity',
    'cargo','carrier','cold chain','compliance','consignment','consolidation',
    'container','contract logistics','cost control','cross-docking','customs',
    'cycle time','dead stock','delivery order','demand forecasting','depot',
    'distribution','dock management','drop shipping','economic order quantity',
    'efficiency','end-to-end','enterprise resource planning','freight','fulfillment',
    'global trade','goods receipt','green logistics','hazardous material','hub',
    'inbound logistics','inspection','intermodal','inventory','inventory control',
    'inventory turnover','invoice','just-in-time','kanban','last mile',
    'lead time','lean logistics','logistics','lot tracking','make-to-order',
    'make-to-stock','manifest','material handling','mode of transport','multimodal',
    'on-time delivery','order cycle','order fulfillment','order management',
    'outbound logistics','outsourcing','packing list','pallet','pick and pack',
    'planning','port of entry','process flow','procurement','production planning',
    'purchase order','quality control','receiving','replenishment','RFID',
    'risk management','routing','safety stock','schedule','sea freight',
    'shipment','shipper','shipping','SKU','sourcing','supplier','supplier management',
    'supply chain resilience','supply chain visibility','sustainability',
    'tariff','trade lane','transportation management','truckload','unit load',
    'value stream','vendor managed inventory','warehouse','warehousing',
    'air freight','cold storage','customs brokerage','demand planning',
    'digital supply chain','distribution center','fleet management',
    'forward logistics','fourth-party logistics','freight brokerage',
    'freight forwarder','inventory accuracy','inventory management',
    'ISO certification','last-mile delivery','lean manufacturing','logistics cost',
    'logistics network','logistics partner','material requirement planning',
    'net landed cost','network design','order accuracy','order-to-cash',
    'outbound freight','performance metrics','point of sale','predictive logistics',
    'process optimization','product lifecycle','raw material','reorder point',
    'return merchandise authorization','reverse logistics','sales order',
    'service level agreement','slow-moving inventory','smart logistics',
    'supply chain analytics','supply chain design','supply chain finance',
    'supply chain planning','supply disruption','third-party logistics',
    'total landed cost','trade compliance','transit time','transportation cost'
]

TIER3_REALESTATE = [
    'absorption rate','acreage','affidavit of title','affordable housing',
    'air rights','amenity','amortization','appraisal','assessed value',
    'assignment','assumable mortgage','balloon payment','blueprint','bridge loan',
    'broker','building code','buy-to-let','buyer market','cap rate','capital gain',
    'cash-out refinance','certificate of occupancy','closing','closing costs',
    'co-ownership','commercial real estate','comparable sales','condominium',
    'conveyance','co-op','covenants','deed','deed in lieu','deed of trust',
    'default','down payment','due diligence','easement','encumbrance',
    'equity','earnest money','escrow','estate','facade','fair market value',
    'feasibility study','fee simple','fixed-rate mortgage','flipping','floor plan',
    'forbearance','foreclosure','ground lease','gross lease','home inspection',
    'homeowners association','homeownership','housing market','income property',
    'joint tenancy','landlord','land use','lease','leaseback','lender','lien',
    'listing price','loan-to-value','lock-in rate','lot','market analysis',
    'market value','metes and bounds','mixed-use','mortgage','net lease',
    'open house','owner-occupied','performance bond','plat','pre-approval',
    'prepayment penalty','principal','private mortgage','property management',
    'property tax','purchase agreement','quiet title','real estate agent',
    'real estate investment trust','real estate portfolio','renovation',
    'rent roll','residential','right of way','sale price','seller market',
    'setback','short sale','survey','syndication','tenancy in common',
    'tenant','title','title insurance','title search','triple net lease',
    'underwriting','vacancy rate','variable rate mortgage','zoning'
]

TIER3_SOCIAL = [
    'acculturation','adaptation','affect','agency','aggression','alienation',
    'altruism','anomie','anthropology','anxiety','archetype','assimilation',
    'attachment','attribution','authority','behavior','belief','bias','bonding',
    'bystander effect','capitalist','causal','class','cognition','cohesion',
    'collective','communication','compliance','concept','conflict','conformity',
    'constructivism','consumerism','control','cooperation','correlation','culture',
    'decision-making','dehumanization','democracy','demographic','determinism',
    'deviance','discourse','discrimination','displacement','diversity',
    'dominance','economics','elite','emotion','empathy','empiricism','ethics',
    'ethnicity','ethnography','exclusion','feminism','field research','focus group',
    'free will','functionalism','gender','globalization','group dynamics',
    'hegemony','hierarchy','human behavior','human rights','hypothesis',
    'identity','ideology','immigration','inequality','in-group','institutional',
    'integration','interaction','interpretation','intersectionality','labor',
    'leadership','legitimacy','media influence','migration','minority',
    'morality','motivation','multiculturalism','nationalism','networking',
    'norm','obedience','observation','opinion','organization','out-group',
    'paradigm','participant observation','patriarchy','perception','pluralism',
    'political economy','politics','post-colonialism','poverty','power',
    'prejudice','privilege','protest','psychoanalysis','psychology','public opinion',
    'race','rationalism','rebellion','reference group','religion','representation',
    'research methods','resource allocation','role','sample','sanction',
    'secularism','self-concept','social capital','social change','social control',
    'social identity','social movement','social network','social norms',
    'social stratification','socialization','socioeconomic','sociology','solidarity',
    'stigma','structural','subculture','survey','symbol','system','theory',
    'trust','unconscious bias','urbanization','values','welfare','worldview'
]

TIER3_GLOBAL = [
    'alliance','asylum','bilateral','border','civil war','coalition',
    'collective security','colonialism','comity','communique','conflict',
    'consulate','containment','counterterrorism','coup','cultural exchange',
    'customs union','cyber warfare','decolonization','democracy','detente',
    'deterrence','developing world','diaspora','diplomacy','diplomat',
    'disarmament','economic development','economic integration','embassy',
    'emerging market','espionage','extradition','foreign aid','foreign policy',
    'free trade','G20','geopolitics','globalization','governance','heads of state',
    'humanitarian','human rights','hybrid warfare','immigration','imperialism',
    'information warfare','insurgency','intelligence','international community',
    'international law','international trade','intervention','isolationism',
    'multilateralism','nationalism','NATO','negotiation','neutrality','NGO',
    'non-proliferation','normalization','nuclear deterrence','occupation',
    'peacekeeping','political asylum','proxy war','rapprochement','ratification',
    'realpolitik','recognition','refugee','regime change','sanctions','security',
    'soft power','sovereignty','sphere of influence','state actor','summit',
    'supranational','terrorism','trade agreement','treaty','tribunal','truce',
    'unilateralism','United Nations','WTO'
]

# ─── GENERATE OUTPUT ──────────────────────────────────────────────────────

def make_list(name, words, preferred_pos=None):
    entries = []
    for w in words:
        e = safe_entry(w, preferred_pos)
        tup = (
            e[0].replace("'", "\\'"),
            e[1],
            e[2].replace("'", "\\'").replace('"', '\\"'),
            e[3].replace("'", "\\'"),
            e[4].replace("'", "\\'"),
            e[5].replace("'", "\\'")
        )
        entries.append(tup)
    return name, entries

print("Generating vocabulary entries from WordNet...", file=sys.stderr)

all_sections = [
    # Tier 1
    ('extra_basic_actions',          TIER1_EXTRA_VERBS,  'v'),
    ('extra_common_adjectives',      TIER1_EXTRA_ADJ,    'a'),
    ('extra_essential_nouns',        TIER1_EXTRA_NOUNS,  'n'),
    ('extra_time_numbers',           TIER1_EXTRA_TIME,   None),
    ('extra_emotions_states',        TIER1_EXTRA_EMOTIONS, 'n'),
    ('extra_greetings_social',       TIER1_EXTRA_SOCIAL, None),
    ('extra_connectors',             TIER1_EXTRA_CONNECTORS, None),
    # Tier 2
    ('extra_business_mgmt',          TIER2_BIZ,   'n'),
    ('extra_finance_economics',      TIER2_FIN,   'n'),
    ('extra_communication_presentations', TIER2_COMM, 'n'),
    ('extra_analysis_research',      TIER2_ANALYSIS, 'n'),
    ('extra_technology_digital',     TIER2_TECH,  'n'),
    ('extra_legal_compliance',       TIER2_LEGAL, 'n'),
    ('extra_hr_management',          TIER2_HR,    'n'),
    ('extra_marketing_sales',        TIER2_MKT,   'n'),
    ('extra_academic_writing',       TIER2_ACAD,  'n'),
    # Tier 3
    ('extra_healthcare_medicine',    TIER3_HEALTH, 'n'),
    ('extra_science_engineering',    TIER3_SCI,   'n'),
    ('extra_it_software',            TIER3_IT,    'n'),
    ('extra_law_governance',         TIER3_LAW,   'n'),
    ('extra_environmental',          TIER3_ENV,   'n'),
    ('extra_education_teaching',     TIER3_EDU,   'n'),
    ('extra_arts_media_culture',     TIER3_ARTS,  'n'),
    ('extra_supply_chain',           TIER3_SUPPLY, 'n'),
    ('extra_real_estate',            TIER3_REALESTATE, 'n'),
    ('extra_social_sciences',        TIER3_SOCIAL, 'n'),
    ('extra_global_affairs',         TIER3_GLOBAL, 'n'),
]

out_lines = ['# Auto-generated supplementary vocabulary data (WordNet)\n']
total = 0
for var_name, word_list, pos in all_sections:
    print(f"  Building {var_name} ({len(word_list)} words)...", file=sys.stderr)
    out_lines.append(f'{var_name} = [')
    for w in word_list:
        e = safe_entry(w, pos)
        d = e[2].replace("'", "\\'")
        ex = e[3].replace("'", "\\'")
        s = e[4].replace("'", "\\'")
        a = e[5].replace("'", "\\'")
        out_lines.append(f"    ('{e[0]}', '{e[1]}', '{d}', '{ex}', '{s}', '{a}'),")
        total += 1
    out_lines.append(']\n')

with open('/Users/vmandalapu/EnglishLearning/vocab_extra.py', 'w') as f:
    f.write('\n'.join(out_lines))

print(f"Done. Generated {total} entries -> vocab_extra.py", file=sys.stderr)

# ── ADDITIONAL WORD LISTS (BATCH 2) ────────────────────────────────────────

EXTRA2_VERBS = [
    'abolish','abstain','accelerate','acclaim','accommodate','accuse',
    'adhere','adjourn','adjudicate','admonish','advocate','aggravate',
    'aggregate','align','alleviate','allocate','amplify','animate',
    'annotate','appease','arbitrate','assert','assign','assuage',
    'authorize','automate','bolster','brief','broker','bypass',
    'calibrate','canvass','certify','cite','clarify','classify',
    'commission','compile','compress','compute','conceive','confirm',
    'connect','contest','contextualize','counteract','curtail',
    'debate','decipher','decompose','deduce','delegate','depict',
    'derive','detect','differentiate','disclose','dismiss','dispute',
    'diversify','document','eliminate','embed','emerge','endorse',
    'engage','enrich','enumerate','escalate','examine','exceed',
    'extract','filter','finalize','fulfill','gauge','generate',
    'harmonize','highlight','hypothesize','identify','impose','index',
    'indicate','induce','inform','initiate','inspect','integrate',
    'interpret','investigate','justify','leverage','link','maintain',
    'map','minimize','negotiate','normalize','notify','obtain',
    'orchestrate','outline','override','pause','perform','persist',
    'pilot','prioritize','process','project','promote','propose',
    'publish','qualify','quantify','query','reason','reconcile',
    'recruit','regulate','reinforce','reject','replicate','resolve',
    'retain','revise','screen','segment','simplify','specify',
    'standardize','stimulate','subscribe','sustain','synthesize',
    'tabulate','target','track','transform','translate','trigger',
    'unify','update','validate','weight'
]

EXTRA2_ADJ2 = [
    'adaptive','additive','adjacent','aggregated','aligned','allocated',
    'ambiguous','analytical','applicable','arbitrary','assertive',
    'asymmetric','attentive','auditable','authoritative','autonomous',
    'bilateral','binding','categorical','centralized','cohesive',
    'collaborative','comparable','concurrent','conditional','configurable',
    'conscious','consolidated','contextual','convergent','credible',
    'decentralized','declarative','definitive','deliberate','detailed',
    'deterministic','discrete','driven','durable','empirical','encrypted',
    'equitable','exclusive','executable','experimental','explicit',
    'focused','foundational','grounded','hierarchical','holistic',
    'immersive','impartial','implicit','incremental','independent',
    'indirect','influential','inherent','initiated','integrated',
    'interdependent','iterative','justified','lateral','layered',
    'lean','linear','linked','logical','measurable','modular',
    'motivated','networked','neutral','normalized','objective','operational',
    'optimized','organized','parallel','permanent','practical','precise',
    'predefined','prioritized','proactive','procedural','projected',
    'proportionate','purposeful','qualified','quantifiable','reactive',
    'refined','regulated','repeatable','representative','required',
    'responsive','responsible','revised','robust','scalable',
    'standardized','strategic','sustainable','systematic','tactical',
    'trackable','transferable','transformative','transparent','unified',
    'value-driven','verifiable','virtual','weighted'
]

EXTRA2_NOUNS2 = [
    'abstraction','acceleration','acceptance','accessibility','achievement',
    'acknowledgment','acquisition','adaptation','adoption','advancement',
    'advocacy','affiliation','agenda','agent','alertness','allocation',
    'ambiguity','ambition','analysis','application','arbitration','array',
    'assertion','assessment','association','assumption','attainment',
    'attribution','audit','authority','automation','autonomy','awareness',
    'barrier','blueprint','boundary','calibration','capacity','catalyst',
    'challenge','channel','characteristic','choice','clarity','classification',
    'cluster','collaboration','commitment','commodity','comparison','complexity',
    'component','concentration','concept','conclusion','configuration',
    'consensus','consistency','consolidation','constraint','contingency',
    'continuity','convergence','credibility','criterion','cross-reference',
    'cycle','data point','decision tree','definition','delivery','demographic',
    'dependency','derivation','designation','differentiation','directive',
    'disclosure','discovery','distribution','domain','duration','effectiveness',
    'element','enabler','environment','estimation','evaluation','expectation',
    'expertise','exposure','extension','extraction','failure','finding',
    'formulation','foundation','generalization','gradient','guidance',
    'implementation','implication','indicator','integration','interpretation',
    'intervention','iteration','justification','key factor','landscape',
    'leverage','lifecycle','limitation','linkage','mechanism','milestone',
    'mode','narrative','need','norm','notion','operationalization',
    'perspective','positioning','principle','prioritization','proposition',
    'quantity','rationale','realization','reference point','relationship',
    'representation','resolution','segmentation','sensitivity','signal',
    'solution','specification','threshold','transformation','trend',
    'uncertainty','utilization','validation','workflow'
]

EXTRA2_PROFESSIONAL = [
    'agile team','alignment meeting','business case','business continuity',
    'business intelligence','business process','capacity planning',
    'case management','change agent','change control','chief executive',
    'chief financial officer','chief operating officer','client engagement',
    'collaboration platform','competitive intelligence','compliance audit',
    'conflict management','contract management','continuous improvement',
    'corporate social responsibility','cost allocation','crisis communication',
    'cross-border','customer success','data management','decision framework',
    'delivery model','department head','design thinking','digital strategy',
    'discovery phase','employee advocacy','engagement model','enterprise value',
    'escalation path','executive leadership','executive sponsor','exit plan',
    'financial modeling','go-live','governance framework','growth strategy',
    'headcount planning','high-level design','incident management',
    'industry knowledge','initiative roadmap','innovation lab','integrated plan',
    'investment thesis','key decision','knowledge management','launch strategy',
    'leadership pipeline','lean process','lessons learned','management review',
    'maturity model','operating budget','operational risk','organizational change',
    'performance framework','planning cycle','post-mortem','pricing strategy',
    'process owner','product roadmap','program management','project charter',
    'project governance','project lifecycle','quality assurance','quarterly review',
    'rapid prototyping','reporting structure','resource management','risk register',
    'root cause','run rate','scenario planning','scope management','senior leadership',
    'service delivery','service model','skills assessment','solution design',
    'sprint review','staffing model','standard operating procedure',
    'strategic alignment','strategic planning','success criteria','talent review',
    'technology roadmap','test plan','time management','total cost of ownership',
    'transformation program','value delivery','value stream mapping',
    'vendor assessment','vision statement','work breakdown structure'
]

EXTRA2_SCIENCE2 = [
    'abiotic','adenosine','aerobic','allele','anaerobic','antibody titer',
    'antioxidant','archaea','ATP','bacterial','binary fission','bioinformatics',
    'biopolymer','biosynthesis','carbohydrate','carbonyl','catabolism',
    'cellular','chemical equilibrium','chemosynthesis','chlorophyll',
    'chromosomal','circadian','codon','collagen','commensal','conjugation',
    'cytoplasm','cytoskeleton','denature','deoxyribose','dipole',
    'dominant allele','double helix','electronegativity','endoplasmic',
    'energetics','enzyme kinetics','eukaryote','fluorescence','fossil record',
    'functional group','gene expression','genetic code','genotype',
    'geochemical','geochronology','glycolysis','halogen','haploid',
    'Hardy-Weinberg','heterozygous','homeothermic','homologous','hydrolysis',
    'immunoglobulin','inorganic','interspecies','intracellular','isothermal',
    'Krebs cycle','kinase','lipid bilayer','membrane potential','messenger RNA',
    'metabolism','mitochondria','mitosis','molecular biology','mutagenesis',
    'noncovalent','nucleotide','operon','osmotic pressure','oxidative',
    'pathogen','PCR','peptide bond','phenotype','phospholipid',
    'phylogenetics','plasmid','polymerase','prokaryote','proteomics',
    'radiocarbon','recessive allele','replication','ribosome','RNA polymerase',
    'selective pressure','solvent','speciation','substrate','symbiosis',
    'telomere','transcription','transfection','translation','transposon',
    'trophic level','ubiquitin','unicellular','vector','vesicle',
    'viral replication','water potential','xenobiotic','zymogen'
]

EXTRA2_MEDICAL2 = [
    'abductor','adductor','adrenal gland','aerobic exercise','albumin',
    'aldosterone','alkaloid','alveoli','amnesia','amylase','analgesic',
    'anaphylaxis','anterior','anticoagulant','antidepressant','antifungal',
    'antigen-antibody','antihypertensive','antihistamine','antiviral',
    'appendectomy','auscultation','axillary','bacteremia','bariatric',
    'basal ganglia','beta-blocker','biopsy','bone marrow','bradycardia',
    'bronchodilator','candidiasis','capillary','catecholamine','cerebellum',
    'cerebral','cholesterol','cirrhosis','cognitive behavioral therapy',
    'colonoscopy','contraception','cortisol','cystitis','cytokine',
    'deep vein thrombosis','degenerative','diaphragm','diastole','diuretic',
    'dopamine','echocardiography','ectopic','embolism','emphysema',
    'encephalopathy','endoscope','epidural','erythrocyte','esophageal',
    'fibromyalgia','gallbladder','gastritis','glucagon','glomerulus',
    'glycemic','hematocrit','hepatic','hernia','histamine','hydrocephalus',
    'hyperglycemia','hypothalamus','hypoxia','immunosuppressant','incubation',
    'infarction','laparoscopy','leukemia','limbic system','lipase',
    'lymphocyte','malignancy','meningitis','microbiome','mitral valve',
    'myocardial infarction','myopathy','nausea','nephrology','neuroplasticity',
    'norepinephrine','nuclear medicine','osteoarthritis','pancreatitis',
    'pathophysiology','peripheral neuropathy','pharmacogenomics','phlebotomy',
    'polypharmacy','postoperative','prediabetes','prescription','prolactin',
    'prophylactic','prostate','psychotherapy','receptor','septicemia',
    'sertraline','serotonin','small intestine','spinal cord','subcutaneous',
    'supine','tachycardia','thyroid','tracheotomy','transfusion',
    'urinalysis','vasodilation','venipuncture','ventricle'
]

EXTRA2_DIGITAL = [
    'adaptive algorithm','adversarial machine learning','agile board',
    'analytics dashboard','API endpoint','application programming',
    'artificial general intelligence','asynchronous processing',
    'augmented reality','automated reasoning','backpressure','batch job',
    'behavioral analytics','binary classification','bitwise operation',
    'black box testing','branch prediction','byte stream','caching layer',
    'capability maturity','cloud-native application','code generation',
    'cognitive computing','cold start','compute cluster','context window',
    'conversational AI','data augmentation','data catalog','data contract',
    'data drift','data engineering','data fabric','data lake house',
    'data lineage','data mesh','data normalization','data observability',
    'data orchestration','data persistence','data plane','data product',
    'data residency','data sovereignty','dead code','decision intelligence',
    'declarative programming','deep dive','dependency graph',
    'developer portal','distributed ledger','docker compose','domain event',
    'dynamic programming','edge AI','enterprise integration','entity resolution',
    'eventual consistency','event streaming','explainable AI','exploratory testing',
    'external API','fan-out','feature engineering','feature store','federation',
    'forward propagation','foundation model','generative AI','graph database',
    'guardrails','hybrid cloud','hyperparameter','in-memory database',
    'inference engine','integration pattern','intelligent automation',
    'internal developer platform','knowledge graph','large language model',
    'latent space','low-latency','low-level design','MLOps','model deployment',
    'model drift','model registry','multi-agent','multi-modal AI',
    'network partition','network protocol','neural architecture','node graph',
    'object storage','on-device AI','online learning','parameter tuning',
    'platform as a service','policy engine','predictive model','prompt engineering',
    'retrieval augmented generation','semantic search','service contract',
    'signal processing','smart contract','software bill of materials',
    'stream processing','synthetic data','task orchestration','time-series database',
    'tokenization','transfer learning','transformer model','vector database',
    'zero-shot learning'
]

all_sections2 = [
    ('extra2_verbs',         EXTRA2_VERBS,        'v'),
    ('extra2_adjectives',    EXTRA2_ADJ2,         'a'),
    ('extra2_nouns',         EXTRA2_NOUNS2,       'n'),
    ('extra2_professional',  EXTRA2_PROFESSIONAL, 'n'),
    ('extra2_science',       EXTRA2_SCIENCE2,     'n'),
    ('extra2_medical',       EXTRA2_MEDICAL2,     'n'),
    ('extra2_digital',       EXTRA2_DIGITAL,      'n'),
]

print("Generating batch 2 vocabulary entries...", file=sys.stderr)
out_lines2 = ['# Auto-generated supplementary vocabulary data batch 2\n']
total2 = 0
for var_name, word_list, pos in all_sections2:
    print(f"  Building {var_name} ({len(word_list)} words)...", file=sys.stderr)
    out_lines2.append(f'{var_name} = [')
    for w in word_list:
        e = safe_entry(w, pos)
        d = e[2].replace("'", "\\'")
        ex = e[3].replace("'", "\\'")
        s = e[4].replace("'", "\\'")
        a = e[5].replace("'", "\\'")
        out_lines2.append(f"    ('{e[0]}', '{e[1]}', '{d}', '{ex}', '{s}', '{a}'),")
        total2 += 1
    out_lines2.append(']\n')

with open('/Users/vmandalapu/EnglishLearning/vocab_extra2.py', 'w') as f:
    f.write('\n'.join(out_lines2))

print(f"Batch 2 done. Generated {total2} entries -> vocab_extra2.py", file=sys.stderr)

# ── BATCH 3: Fill to 10,000 ────────────────────────────────────────────────

BATCH3_GENERAL = [
    'abandon','absorb','accessible','acclaim','accommodating','accountability',
    'accumulate','accurate','achievable','adamant','adept','admirable',
    'admittedly','adroit','affirm','agile','alacrity','alertness',
    'altruistic','amicable','ample','anecdote','animated','anticipate',
    'aplomb','appease','apt','arbitrary','ardent','aspire','astute',
    'attentive','authentic','avid','balanced','blunt','candid',
    'capable','cardinal','caring','cautious','charitable','cheerful',
    'civic','clever','coherent','committed','competent','concise',
    'confident','conscientious','considerate','constructive','cooperative',
    'courageous','creative','credible','cultivate','curious','daring',
    'decisive','deliberate','dependable','diligent','dignified','discern',
    'disciplined','driven','durable','earnest','economical','effective',
    'elegant','eloquent','embrace','empathic','encourage','energetic',
    'enthusiastic','equitable','exact','excellent','experienced','expert',
    'fair','faithful','fearless','focused','forthright','frank',
    'friendly','frugal','genuine','grateful','gracious','hardworking',
    'harmonious','helpful','honest','humble','imaginative','impartial',
    'incisive','inclusive','independent','industrious','initiative',
    'insightful','inspiring','integrous','intellectually','intentional',
    'inquisitive','keen','kind','knowledgeable','leader','level-headed',
    'loyal','lucid','meticulous','mindful','motivated','nimble',
    'nurturing','objective','observant','open-minded','optimistic',
    'organized','original','passionate','patient','perceptive',
    'persistent','persuasive','principled','proactive','productive',
    'professional','punctual','purposeful','rational','receptive',
    'reflective','reliable','resourceful','respectable','responsible',
    'rigorous','self-aware','sensible','skilled','solution-oriented',
    'steadfast','strategic','tactful','team-player','thorough',
    'thoughtful','trustworthy','versatile','visionary','warm','wise',
    'zealous','adaptive','analytical','assertive','collaborative',
    'communicative','curious','decisive','empathetic','entrepreneurial',
    'flexible','growth-minded','innovative','iterative','motivated',
    'resilient','self-directed','systematic','transformational'
]

BATCH3_FINANCE2 = [
    'accrued interest','active management','alpha','angel investor',
    'annual report','asset class','asset management','asset pricing',
    'auction','back office','balance of trade','bank run',
    'Basel III','behavioral finance','bond market','book value',
    'breakout','bridge financing','budget deficit','business cycle',
    'buy-and-hold','capital adequacy','capital allocation',
    'capital markets','carry trade','cash management','central bank',
    'clearing house','close-end fund','collateral management',
    'commodities market','compound annual growth rate','contractionary',
    'convertible note','corporate bond','counterparty','credit bureau',
    'credit default swap','credit history','credit spread','crowdfunding',
    'currency hedge','current account','cyclical stock','debt capital',
    'debt financing','debt-to-equity','deleveraging','demand deposit',
    'derivative pricing','divestiture','dividend yield','dollar cost averaging',
    'double-entry','early-stage','earnings before interest and taxes',
    'economic moat','effective tax rate','emerging market debt',
    'equity dilution','equity multiple','equity premium','exchange-traded fund',
    'expense ratio','extension risk','factor investing','financial covenant',
    'financial instrument','financial modeling','financial ratio',
    'fiscal stimulus','fixed income','floating rate','follow-on offering',
    'forward looking','fund of funds','general partner','going concern',
    'gross national product','growth equity','hard currency',
    'hedge ratio','high-yield bond','holding period','hurdle rate',
    'hybrid security','income fund','index fund','inflation hedge',
    'infrastructure fund','initial margin','institutional investor',
    'interest coverage','investment mandate','investment return',
    'issuer rating','leverage buyout','liability management',
    'liquid asset','liquidity premium','loan covenant','macro economics',
    'margin call','market efficiency','market liquidity','mark-to-market',
    'mezzanine financing','mid-cap','minimum viable return',
    'momentum investing','monetary tightening','money market','net asset value',
    'net debt','net margin','non-performing loan','open market operations',
    'operating income','opportunity set','option pricing','over-the-counter',
    'passive investing','payback period','payment terms','portfolio risk',
    'price action','price discovery','prime rate','private equity',
    'profit and loss','pro forma','quantitative finance','recapitalization',
    'regulatory capital','reinvestment risk','relative value','repo rate',
    'retained earnings','risk-free rate','risk-reward','rolling returns',
    'running yield','secondary offering','sector rotation','senior debt',
    'settlement date','share repurchase','short interest','small-cap',
    'sovereign debt','special purpose vehicle','spread compression',
    'stock split','subordinated debt','swap rate','systematic risk',
    'tactical asset allocation','tangible book value','tax efficiency',
    'technical analysis','term premium','trading desk','trailing returns',
    'treasury bond','unsystematic risk','upside capture','value factor',
    'venture debt','yield curve control','yield spread'
]

BATCH3_IT2 = [
    'A/B deployment','access management','adaptive bitrate','address space',
    'agile retrospective','alert fatigue','algorithm complexity',
    'analytics engineering','anomaly detection','API versioning',
    'application delivery','application layer','application monitoring',
    'application server','artifact registry','atomic operation',
    'audit log','automated provisioning','availability zone',
    'background process','baseline performance','binary compatibility',
    'blue-green deployment','canary deployment','change detection',
    'chaos engineering','cloud bursting','cloud cost optimization',
    'cloud-first strategy','cluster autoscaling','code coverage',
    'code smell','command pattern','compliance as code',
    'compute instance','concurrent request','consumer group',
    'container image','container orchestration','continuous monitoring',
    'contract testing','cost center','cross-functional team',
    'cursor pagination','custom metric','cyclomatic complexity',
    'dark launch','data center migration','data contract testing',
    'data governance platform','data ingestion','data partitioning',
    'data pipeline orchestration','data serialization','data tier',
    'declarative API','decommission','default namespace','deployment artifact',
    'deployment frequency','design document','developer onboarding',
    'device management','distributed cache','distributed lock',
    'distributed transaction','domain-driven design','dry run',
    'dynamic configuration','dynamic scaling','edge caching',
    'edge function','elastic infrastructure','embedded system',
    'encoding standard','endpoint monitoring','environment variable',
    'error budget','error propagation','event bus','event correlation',
    'event-driven architecture','event replay','execution context',
    'exponential backoff','extensibility','external authentication',
    'failover cluster','feature deployment','feature parity',
    'file system','fine-grained access','firewall rule','first-class function',
    'fleet management','frontend optimization','functional requirement',
    'golden path','graceful degradation','graceful shutdown',
    'graph traversal','health check endpoint','horizontal scaling',
    'hot reload','hybrid deployment','idiomatic code','immutable data',
    'impact analysis','incident lifecycle','infrastructure security',
    'integration contract','integration testing','intent-based networking',
    'internal API','IP address management','isomorphic application',
    'job worker','kernel module','key rotation','label selector',
    'language runtime','leader election','lifecycle management',
    'live traffic','log correlation','log retention','log shipping',
    'machine image','managed service','manifest file','mean time to detect',
    'mean time to repair','memory management','message format',
    'metric aggregation','microservice mesh','minimal footprint',
    'model serving','monorepo','mount point','multi-cluster',
    'multi-region deployment','namespace isolation','non-functional requirement',
    'object lifecycle','offline first','on-call rotation',
    'open telemetry','operational runbook','over provisioning',
    'page fault','partition key','passive monitoring','patch management',
    'permission scope','persistent volume','platform abstraction',
    'platform service','plugin architecture','policy enforcement',
    'predictive scaling','private registry','producer-consumer',
    'production readiness','profile-guided optimization',
    'programmatic access','progressive delivery','provisioning script',
    'queuing theory','read-through cache','readiness probe',
    'real-time dashboard','reconciliation loop','recovery point objective',
    'recovery time objective','red-black deployment','release candidate',
    'remote configuration','replica set','repository pattern',
    'resource quota','resource tagging','retry logic','reverse ETL',
    'rolling update','runtime configuration','sample rate',
    'scalability testing','secret management','self-healing',
    'semantic versioning','serverless function','service account',
    'service catalog','service discovery mechanism','service graph',
    'service level objective','session token','shadow deployment',
    'shard key','shared nothing architecture','sidecar pattern',
    'slow query','smoke test','software artifact','software manifest',
    'standby replica','state machine','stateful set','sticky session',
    'storage class','structured logging','system observability',
    'tail latency','task runner','tenant isolation','test fixture',
    'timeout configuration','tracing context','traffic management',
    'traffic shaping','transient error','two-phase commit',
    'unstructured data','upstream service','user session',
    'version pinning','vertical scaling','volume mount',
    'warm-up period','watchdog','workflow engine','write-through cache'
]

BATCH3_GRAMMAR = [
    'abbreviation','accusative','active voice','adjective clause',
    'adverbial','affirmative','alliteration','anaphora','antecedent',
    'antonym','appositive','article','attributive','auxiliary verb',
    'capitalization','case','clause','collective noun','collocation',
    'colon','comma','common noun','compound sentence','conditional',
    'conjunction','connotation','contraction','copula','countable',
    'dangling modifier','definite article','demonstrative','denotation',
    'determiners','diction','direct object','discourse marker',
    'ellipsis','embedded clause','emphasis','exclamation','expletive',
    'figurative language','finite verb','fragment','future perfect',
    'gerund','grammar','hedging','hyphen','idiom','imperative',
    'indefinite article','independent clause','indicative','indirect speech',
    'infinitive','inflection','interjection','interrogative','intonation',
    'irregular verb','linking verb','main clause','metaphor',
    'modal verb','modifier','morpheme','negative','nominalization',
    'nonfinite','noun phrase','object','onomatopoeia','paragraph',
    'parallel structure','passive voice','past participle','past perfect',
    'phoneme','phrase','plural','possessive','predicate','prefix',
    'preposition','present continuous','present perfect','pronoun',
    'proper noun','punctuation','question tag','quotation marks',
    'register','relative clause','reported speech','rhetorical question',
    'root word','run-on sentence','semicolon','sentence structure',
    'simile','simple sentence','singular','slang','subject','subjunctive',
    'subordinate','suffix','syntax','tense','third person',
    'transitive','uncountable','understatement','verb','verb phrase',
    'vocabulary','voice','wordplay','written grammar'
]

BATCH3_SOFT_SKILLS = [
    'accountability','active listening','adaptability','agility',
    'ambition','assertiveness','attention to detail','attentiveness',
    'attitude','boundary setting','career development','clarity',
    'collaboration','commitment','communication','compassion',
    'conflict management','continuous learning','creativity',
    'critical thinking','cultural competence','curiosity',
    'decision-making','delegation','dependability','determination',
    'digital literacy','diplomacy','drive','emotional intelligence',
    'emotional regulation','empathy','enthusiasm','entrepreneurial',
    'equity mindset','ethics','feedback receptivity','flexibility',
    'focus','follow-through','grit','growth mindset','helpfulness',
    'honesty','humility','influence','initiative','innovative',
    'integrity','interpersonal skills','kindness','lateral thinking',
    'leadership','learning agility','listening','logic',
    'mentorship','motivation','multitasking','negotiation',
    'networking','openness','optimism','organization','ownership',
    'patience','perception','perseverance','personal effectiveness',
    'perspective-taking','problem-solving','professionalism',
    'project management','public speaking','purpose','quality',
    'rapport','reliability','resilience','resourcefulness',
    'responsibility','risk-taking','self-awareness','self-discipline',
    'self-management','service orientation','situational awareness',
    'social skills','stakeholder management','storytelling',
    'stress management','strategic thinking','tact','teamwork',
    'technical aptitude','tenacity','thoughtfulness','time management',
    'trust building','verbal communication','work ethic','written communication'
]

BATCH3_CROSSCUTTING = [
    'above-the-line','action item','ad hoc','ahead of schedule',
    'align expectations','annual cycle','approve budget','at scale',
    'baseline metric','best effort','bottom line','break-even',
    'bring to table','budget constraint','business outcome','by design',
    'call to action','carried forward','catch up','chain of command',
    'circle back','close the loop','consensus building','core assumption',
    'cost-effective','course correct','cover the bases','critical path',
    'cross-cutting','current state','cut across','day-to-day',
    'decision log','deliverable owner','dial up','direct report',
    'double-loop','drive value','early adopter','efficiency gain',
    'end goal','end state','end-to-end ownership','escalation chain',
    'fast follower','final output','first principle','flag it',
    'forward-looking','full picture','gaps and opportunities',
    'ground-level','grow the pie','hard stop','heads-up',
    'high-level view','hit the ground running','hold accountable',
    'impact-driven','in the weeds','input-output','iterate quickly',
    'key insight','knowledge transfer','lessons learned','level set',
    'lift and shift','loop in','manage up','move the needle',
    'north star','off-track','on-track','open item','out-of-scope',
    'parking lot','peer alignment','pick up the slack','pilot program',
    'plan of action','play to strengths','quick win','read-out',
    'realistic target','red flag','risk appetite','run the numbers',
    'scope creep','set the tone','sign off','skin in the game',
    'solid foundation','stay on course','stay the course',
    'stretch goal','table stakes','take ownership','take stock',
    'think outside the box','to be confirmed','touch points',
    'transparency culture','up-front','walk the talk',
    'whiteboard session','win-win','work backward','work stream'
]

all_sections3 = [
    ('extra3_general',       BATCH3_GENERAL,       None),
    ('extra3_finance',       BATCH3_FINANCE2,      'n'),
    ('extra3_it',            BATCH3_IT2,           'n'),
    ('extra3_grammar',       BATCH3_GRAMMAR,       None),
    ('extra3_soft_skills',   BATCH3_SOFT_SKILLS,   'n'),
    ('extra3_crosscutting',  BATCH3_CROSSCUTTING,  None),
]

print("Generating batch 3 vocabulary entries...", file=sys.stderr)
out_lines3 = ['# Auto-generated supplementary vocabulary data batch 3\n']
total3 = 0
for var_name, word_list, pos in all_sections3:
    print(f"  Building {var_name} ({len(word_list)} words)...", file=sys.stderr)
    out_lines3.append(f'{var_name} = [')
    for w in word_list:
        e = safe_entry(w, pos)
        d = e[2].replace("'", "\\'")
        ex = e[3].replace("'", "\\'")
        s = e[4].replace("'", "\\'")
        a = e[5].replace("'", "\\'")
        out_lines3.append(f"    ('{e[0]}', '{e[1]}', '{d}', '{ex}', '{s}', '{a}'),")
        total3 += 1
    out_lines3.append(']\n')

with open('/Users/vmandalapu/EnglishLearning/vocab_extra3.py', 'w') as f:
    f.write('\n'.join(out_lines3))

print(f"Batch 3 done. Generated {total3} entries -> vocab_extra3.py", file=sys.stderr)

# ── BATCH 4: Final words to 10,000 ────────────────────────────────────────

BATCH4_IDIOMS = [
    'hit the nail on the head','bite the bullet','under the weather',
    'break a leg','cut corners','hit the books','go back to basics',
    'think on your feet','get the ball rolling','put your foot down',
    'burn the midnight oil','get straight to the point','at the drop of a hat',
    'bite off more than you can chew','give the benefit of the doubt',
    'back to the drawing board','beat around the bush','behind the scenes',
    'bend over backwards','beside the point','blow your own trumpet',
    'bring to the table','by the book','call it a day','climb the ladder',
    'cover all bases','cut to the chase','deliver the goods','dig deeper',
    'draw a blank','draw conclusions','drop the ball','face the music',
    'fall behind','figure out','fill in the blanks','find common ground',
    'follow through','get to the bottom','give credit where due',
    'give the go-ahead','go against the grain','go by the numbers',
    'go off track','go over the top','go the extra mile','heads and tails',
    'hold your ground','in the pipeline','in the same boat','jump the gun',
    'keep tabs on','keep the ball rolling','lay groundwork','lead by example',
    'leave no stone unturned','let the cat out of the bag','make a case',
    'make ends meet','make headway','make the cut','manage expectations',
    'miss the mark','nail it down','off the record','off the top of head',
    'on the same page','on track','open can of worms','out of the loop',
    'paint the big picture','pass the buck','pick up steam',
    'piece it together','play devil advocate','play it by ear',
    'point in the right direction','pull strings','pull the plug',
    'put it in perspective','raise red flag','raise the bar',
    'rise to occasion','rule of thumb','run the show','safe to say',
    'seal the deal','shift the focus','show results','spread too thin',
    'steer the conversation','step up to plate','stick to the plan',
    'straighten things out','take it from top','take the lead',
    'tie up loose ends','tip of the iceberg','turn a corner',
    'turn the tide','up for grabs','walk through it','win hands down'
]

BATCH4_COMPOUND_VOCAB = [
    'action-oriented','all-inclusive','best-in-class','big-picture',
    'bottom-up','broad-based','business-critical','client-centric',
    'cloud-based','co-creation','cost-efficient','customer-centric',
    'data-centric','decision-ready','detail-oriented','double-digit',
    'end-to-end','enterprise-grade','evidence-based','fact-based',
    'far-reaching','first-mover','fit-for-purpose','forward-thinking',
    'full-scale','future-proof','gap-closing','goal-oriented',
    'ground-breaking','hands-on','high-impact','high-performing',
    'high-priority','high-value','holistic-view','horizontal-scaling',
    'impact-focused','industry-leading','information-driven','insight-led',
    'integrated-approach','iterative-process','just-in-time','just-in-case',
    'key-value','knowledge-based','large-scale','learning-oriented',
    'long-term','market-driven','metrics-driven','mission-critical',
    'multi-dimensional','multi-disciplinary','multi-faceted','multi-layered',
    'multi-stakeholder','need-based','next-generation','objective-based',
    'outcome-driven','people-first','performance-driven','phase-based',
    'platform-agnostic','policy-based','portfolio-level','post-implementation',
    'pre-approved','priority-driven','process-driven','product-led',
    'project-based','purpose-built','purpose-driven','quality-focused',
    'rapid-growth','result-oriented','revenue-generating','risk-based',
    'role-based','rule-based','scalable-solution','science-based',
    'sector-specific','self-service','service-oriented','short-term',
    'skill-based','solution-driven','standard-based','step-by-step',
    'structured-approach','success-oriented','system-wide','target-driven',
    'team-based','technology-enabled','time-bound','top-down',
    'use-case','value-added','value-based','vendor-neutral',
    'well-defined','win-win-outcome','zero-defect','zero-touch'
]

BATCH4_BUSINESS_COMMS = [
    'action required','as discussed','as per our conversation',
    'attached herewith','best wishes','brief note','call to discuss',
    'cc the team','circulate to all','clarification needed',
    'confidence level','confirm receipt','copy for records',
    'cross-reference','current status update','dated reference',
    'decision pending','defer to next meeting','detailed summary',
    'disregard previous','draft version','due by close of business',
    'email chain','end of day','escalate if needed','final draft',
    'flag for review','for immediate action','for information only',
    'for your awareness','forwarded as requested','further to discussion',
    'going forward','happy to assist','high priority item',
    'immediate response','in accordance with','in confidence',
    'in line with','in reference to','in response to your query',
    'in scope','keep me informed','kindly action','kindly confirm',
    'kindly revert','kindly refer','latest update','loop me in',
    'mark as urgent','meeting agenda','meeting summary','memo issued',
    'need your sign-off','next step action','no further action',
    'noted with thanks','official communication','on behalf of',
    'ongoing basis','open to discussion','out of office',
    'pending approval','pending confirmation','per our agreement',
    'please advise','please expedite','please find attached',
    'please forward','please note','point of contact','positive response',
    'prompt action','proper channels','proposed timeline','quick recap',
    'read and acknowledged','refer to earlier','regarding your request',
    'remainder of the points','respond at earliest','review and comment',
    'revised document','see attached','seek clarification','sign off required',
    'submit report','take appropriate steps','take note of',
    'timeframe agreed','to be addressed','to confirm',
    'to discuss further','to follow up on','to recap',
    'to reiterate','to summarize','top priority','under review',
    'we are aligned','will revert','with reference to','your acknowledgment'
]

BATCH4_ACADEMIC2 = [
    'academic paper','academic publishing','academic register',
    'academic rigor','academic standards','annotated bibliography',
    'anthology','argumentation','case analysis','citation format',
    'clarity of thought','close analysis','coherent argument',
    'comparative study','conceptual clarity','contention',
    'contextual analysis','counter-evidence','critical appraisal',
    'critical evaluation','critical lens','critical perspective',
    'cross-disciplinary','cultural context','data interpretation',
    'debate structure','definitional framework','desk research',
    'developing argument','dialectical analysis','discourse analysis',
    'documentation analysis','empirical data','evaluative essay',
    'extended essay','field notes','first-person narrative',
    'focus question','footnote citation','formal register',
    'framing device','gap in literature','generating ideas',
    'graduate research','historical context','hypothesis testing',
    'information literacy','intellectual discourse','journal writing',
    'knowledge claims','knowledge construction','language register',
    'leading argument','lexical choice','line of argument',
    'literature synthesis','logical coherence','logical fallacy',
    'main contention','manuscript review','margin notes',
    'methodological approach','methodological rigor','note-taking strategy',
    'open thesis','oral defense','organizing ideas','original research',
    'paragraph cohesion','paraphrase technique','peer criticism',
    'plagiarism detection','position paper','primary argument',
    'problem statement','professional writing','proposition',
    'qualitative evidence','quantitative evidence','reading list',
    'referencing system','refutation','research ethics','research field',
    'research instrument','research output','research paradigm',
    'research process','research proposal','research strategy',
    'response essay','review paper','scholarly debate','scholarly sources',
    'scope of study','secondary analysis','seminal work',
    'sentence variety','social constructivism','source credibility',
    'structured argument','student research','subargument',
    'supporting evidence','systematic review','textual analysis',
    'theoretical basis','theoretical lens','thesis defense',
    'thesis statement','transition sentence','use of sources',
    'working thesis','writing conventions','writing framework',
    'writing objective','writing process','writing style guide'
]

BATCH4_WORKPLACE = [
    'action plan','all-hands meeting','annual leave','appraisal cycle',
    'approval workflow','back-to-back meeting','board meeting',
    'budget approval','business update','career conversation',
    'client briefing','client meeting','closing meeting','code of conduct',
    'company policy','contractor role','daily standup','deadline pressure',
    'decision brief','decision log','decision matrix','department budget',
    'department review','employee handbook','employee survey',
    'executive briefing','executive decision','executive meeting',
    'expense claim','feedback session','field team','finance approval',
    'formal review','functional lead','goal alignment','goal setting',
    'governance meeting','handover notes','high-level overview',
    'informal chat','information session','initiative update',
    'interview process','job allocation','key milestone',
    'kick-off meeting','knowledge sharing','leadership call',
    'leadership meeting','learning session','leave approval',
    'lessons learned session','line of reporting','management decision',
    'management team','mandatory training','market update',
    'meeting invitation','meeting notes','meeting request','offsite meeting',
    'operational brief','organization chart','outbox report',
    'overtime request','panel review','parallel workstream',
    'performance conversation','personal objectives','planning meeting',
    'policy guidance','post-project review','process documentation',
    'product review','professional development plan','project kickoff',
    'project status','project team','public holiday','quarterly business',
    'regular catchup','regular one-to-one','remote meeting',
    'reporting line','request for comment','resource allocation',
    'review cycle','role description','salary review','scope document',
    'senior review','shortlist','sign-off document','skills framework',
    'skip-level meeting','sprint planning','staff meeting','status call',
    'steering committee','talent development','team building activity',
    'team charter','team retrospective','timeline review','town hall',
    'transition plan','unit update','video conference','weekly check-in',
    'work allocation','work instruction','work package','workshop session'
]

all_sections4 = [
    ('extra4_idioms',         BATCH4_IDIOMS,        None),
    ('extra4_compound',       BATCH4_COMPOUND_VOCAB, None),
    ('extra4_bizcomms',       BATCH4_BUSINESS_COMMS, None),
    ('extra4_academic',       BATCH4_ACADEMIC2,     None),
    ('extra4_workplace',      BATCH4_WORKPLACE,     None),
]

print("Generating batch 4 vocabulary entries...", file=sys.stderr)
out_lines4 = ['# Auto-generated supplementary vocabulary data batch 4\n']
total4 = 0
for var_name, word_list, pos in all_sections4:
    print(f"  Building {var_name} ({len(word_list)} words)...", file=sys.stderr)
    out_lines4.append(f'{var_name} = [')
    for w in word_list:
        e = safe_entry(w, pos)
        d = e[2].replace("'", "\\'")
        ex = e[3].replace("'", "\\'")
        s = e[4].replace("'", "\\'")
        a = e[5].replace("'", "\\'")
        out_lines4.append(f"    ('{e[0]}', '{e[1]}', '{d}', '{ex}', '{s}', '{a}'),")
        total4 += 1
    out_lines4.append(']\n')

with open('/Users/vmandalapu/EnglishLearning/vocab_extra4.py', 'w') as f:
    f.write('\n'.join(out_lines4))

print(f"Batch 4 done. Generated {total4} entries -> vocab_extra4.py", file=sys.stderr)
grand_total = 2012 + 3995 + 862 + 918 + total4
print(f"\nGrand total (estimated): {grand_total} words", file=sys.stderr)

# ── BATCH 5: Reach 10,000 ─────────────────────────────────────────────────

BATCH5_VOCAB = [
    # Common English verbs not yet covered
    'accelerate','accommodate','accomplish','accord','accuse','adhere',
    'adjourn','administer','admit','advocate','affirm','aggravate','aid',
    'alert','amend','appeal','appreciate','archive','arrange','ascertain',
    'aspire','assemble','associate','attest','audit','authorize','award',
    'block','broadcast','calculate','cancel','capture','certify','challenge',
    'clarify','classify','close','combine','commit','compete','compile',
    'compress','conceptualize','conduct','configure','confirm','connect',
    'consent','consolidate','constrain','construct','consult','contact',
    'convey','coordinate','correct','count','counter','create','customize',
    'debate','decrease','define','delegate','deploy','derive','describe',
    'design','detect','develop','direct','discover','discuss','distribute',
    'document','drive','drop','edit','eliminate','enable','engage','enhance',
    'ensure','establish','examine','exchange','execute','expand','expedite',
    'explain','export','extract','facilitate','file','finalize','flag',
    'focus','forecast','format','foster','fulfil','generate','govern',
    'grant','grow','guide','highlight','implement','improve','initiate',
    'innovate','inspect','integrate','interpret','invest','involve','issue',
    'launch','link','maintain','manage','map','merge','migrate','monitor',
    'motivate','move','navigate','notify','obtain','operate','optimize',
    'organize','outline','process','protect','provide','publish','reach',
    'realize','reconcile','record','reduce','register','reinforce','release',
    'report','request','research','resolve','retain','review','select',
    'send','set up','share','simplify','source','streamline','strengthen',
    'structure','submit','support','track','transfer','trigger','update',
    'upgrade','verify','visualize','withdraw','work','write',
    # Important nouns
    'adaptation','agreement','allocation','amendment','analysis','approach',
    'area','arrangement','assessment','assignment','assumption','authorization',
    'awareness','barrier','basis','batch','block','board','boundary',
    'branch','brief','budget','bulk','bundle','campaign','capacity',
    'case','category','change','channel','circuit','claim','clause',
    'cluster','code','collection','commitment','component','concept',
    'condition','configuration','consent','context','contract','contribution',
    'coordination','core','coverage','criteria','crossroads','cycle',
    'dataset','deadline','decision','demand','deployment','design',
    'destination','direction','domain','driver','effort','enabler',
    'endpoint','entity','environment','escalation','estimate','event',
    'exception','execution','expectation','expertise','exposure','extension',
    'feedback','filter','finding','flag','format','foundation','function',
    'gateway','guidance','guideline','horizon','hypothesis','incentive',
    'index','infrastructure','input','integration','interface','inventory',
    'issue','iteration','label','landscape','launch','layer','lead',
    'lever','line','list','module','monitor','narrative','need','network',
    'note','obligation','operation','option','output','overview','package',
    'pattern','phase','pipeline','plan','platform','plugin','point',
    'position','process','profile','program','protocol','queue','range',
    'release','requirement','resource','result','revision','risk','role',
    'round','rule','sample','schedule','scope','service','signal','stack',
    'standard','structure','summary','target','team','template','threshold',
    'timeline','tool','track','transaction','transformation','value','version',
    'view','vision','workstream',
    # Important adjectives not yet covered
    'accessible','actionable','active','agile','ambitious','applicable',
    'appropriate','automated','available','basic','broad','capable',
    'central','clear','common','compact','complex','configurable',
    'consistent','correct','critical','custom','dedicated','defined',
    'direct','discrete','driven','durable','easy','effective','efficient',
    'established','exact','fast','final','first','flexible','formal',
    'full','global','gradual','immediate','important','independent',
    'interactive','key','large','late','lean','level','limited','logical',
    'long','main','manual','mature','meaningful','minimum','modern',
    'modular','natural','necessary','neutral','new','next','normal',
    'objective','online','optimal','optional','organized','original',
    'parallel','passive','periodic','portable','precise','primary',
    'proper','proven','qualified','quantifiable','ready','real',
    'recurring','regional','regular','reliable','remote','repeatable',
    'required','responsive','robust','safe','scalable','secure',
    'selective','simple','single','smart','solid','standard',
    'structured','suitable','tactical','technical','temporary','thorough',
    'timely','trackable','transferable','trusted','typical','unified',
    'unique','urgent','useful','valid','vertical','visible','wide'
]

BATCH5_PHRASES = [
    'above expectations','address the issue','agree on terms','all parties',
    'as noted above','assess the situation','at a high level','based on data',
    'bring forward','build consensus','by all accounts','call out issues',
    'carry out work','clear communication','close collaboration','confirm details',
    'consistent performance','continuous effort','core objective','cover the gap',
    'critical success factor','cross-team coordination','define the scope',
    'deliver on time','detailed review','develop a plan','direct feedback',
    'drive alignment','effective approach','encourage innovation',
    'ensure quality','establish priorities','evaluate options',
    'execute the plan','final decision','focus on outcomes','formal process',
    'full alignment','gain consensus','get buy-in','give direction',
    'global perspective','goal-oriented approach','handle complexity',
    'high-quality output','identify blockers','implement change',
    'improve efficiency','inform stakeholders','initial assessment',
    'integrated solution','key priorities','key success factors',
    'leverage expertise','maintain standards','manage the process',
    'measure success','meet commitments','mitigate risk',
    'move to action','navigate challenges','next course of action',
    'no surprises','objective assessment','on the right track',
    'open communication','optimize the workflow','outline the plan',
    'own the outcome','partner effectively','performance targets',
    'plan of record','positive momentum','prepare for change',
    'priority items','problem statement','proactive approach',
    'propose a solution','provide clarity','quality standard',
    'raise awareness','reach an agreement','reduce complexity',
    'report progress','resolve conflicts','respond quickly',
    'results-driven','review the plan','right approach','risk mitigation',
    'scale the solution','schedule alignment','set expectations',
    'share best practices','solve the problem','strategic direction',
    'streamline operations','structure the work','support the team',
    'take action','take initiative','target outcome','team commitment',
    'time sensitive','track progress','transform the business',
    'transparent communication','understand requirements',
    'value proposition','well-defined process','work collaboratively',
    'aligned goals','amplify impact','bold vision','clear mandate',
    'collective effort','consistent execution','deep expertise',
    'deliberate action','deliver value','demonstrable impact',
    'develop capabilities','drive performance','embed change',
    'enable growth','focused execution','foster innovation',
    'generate insights','holistic approach','impactful results',
    'inclusive culture','knowledge leadership','meaningful progress',
    'nurture talent','open dialogue','performance culture',
    'purposeful action','rapid iteration','rigorous analysis',
    'shared accountability','sustainable growth','talent excellence',
    'transformative change','unlock potential','upskill workforce',
    'value creation','visionary leadership','world-class performance'
]

all_sections5 = [
    ('extra5_vocab',   BATCH5_VOCAB,   None),
    ('extra5_phrases', BATCH5_PHRASES, None),
]

print("Generating batch 5 vocabulary entries...", file=sys.stderr)
out_lines5 = ['# Auto-generated supplementary vocabulary data batch 5\n']
total5 = 0
for var_name, word_list, pos in all_sections5:
    print(f"  Building {var_name} ({len(word_list)} words)...", file=sys.stderr)
    out_lines5.append(f'{var_name} = [')
    for w in word_list:
        e = safe_entry(w, pos)
        d = e[2].replace("'", "\\'")
        ex = e[3].replace("'", "\\'")
        s = e[4].replace("'", "\\'")
        a = e[5].replace("'", "\\'")
        out_lines5.append(f"    ('{e[0]}', '{e[1]}', '{d}', '{ex}', '{s}', '{a}'),")
        total5 += 1
    out_lines5.append(']\n')

with open('/Users/vmandalapu/EnglishLearning/vocab_extra5.py', 'w') as f:
    f.write('\n'.join(out_lines5))

grand_total = 8329 + total5
print(f"Batch 5 done. Generated {total5} entries -> vocab_extra5.py", file=sys.stderr)
print(f"Grand total: {grand_total} words", file=sys.stderr)

# ── BATCH 6: Cross 10,000 ─────────────────────────────────────────────────

BATCH6A = [
    'absence','acceptance','accident','accomplishment','accusation',
    'achievement','acknowledgment','activation','addiction','adjustment',
    'administration','advertisement','advice','aftermath','agenda',
    'aggression','agreement','allegiance','allowance','alteration',
    'ambiguity','amendment','analogy','animation','announcement',
    'anticipation','anxiety','apology','appreciation','argument',
    'arrangement','articulation','aspiration','assertion','assistance',
    'assumption','attachment','attendance','attitude','audacity',
    'authenticity','authority','automation','avoidance','awareness',
    'background','behavior','belief','belonging','benchmark',
    'boldness','boundary','breakdown','briefing','burden',
    'calculation','capability','caring','caution','certainty',
    'challenge','characteristic','circumstance','clarity','classification',
    'closure','collaboration','commitment','communication','compassion',
    'compensation','complexity','compliance','concentration','concern',
    'confidence','confusion','connection','consideration','consistency',
    'context','contribution','conversation','conviction','cooperation',
    'creativity','crisis','criticism','curiosity','dedication',
    'delay','delivery','determination','development','difference',
    'difficulty','direction','disadvantage','disagreement','disappointment',
    'discipline','discovery','discussion','diversity','doubt',
    'effectiveness','efficiency','empathy','encouragement','engagement',
    'enthusiasm','equality','escalation','evaluation','excellence',
    'exhaustion','expectation','experience','expertise','explanation',
    'expression','failure','fairness','fame','familiarity',
    'flexibility','focus','frustration','fulfillment','generosity',
    'governance','gratitude','growth','guidance','harmony',
    'honesty','humility','identity','imagination','impact',
    'improvement','inclusion','influence','initiative','innovation',
    'inspiration','integrity','intelligence','intention','intuition',
    'investment','isolation','judgment','knowledge','leadership',
    'learning','limitation','loyalty','maturity','meaning',
    'mentorship','mindset','motivation','necessity','networking',
    'objectivity','obligation','openness','opportunity','optimism',
    'ownership','participation','patience','perception','persistence',
    'perspective','pragmatism','precision','preparation','presence',
    'principle','proactivity','professionalism','progress','purpose',
    'quality','recognition','reflection','relationship','relevance',
    'reputation','resilience','respect','responsibility','restraint',
    'sacrifice','satisfaction','security','self-awareness','sensitivity',
    'significance','simplicity','sincerity','skepticism','solidarity',
    'stability','strength','structure','success','support',
    'sustainability','talent','teamwork','tolerance','transformation',
    'transparency','trust','understanding','urgency','validity',
    'value','vision','vulnerability','willingness','wisdom'
]

BATCH6B = [
    'above average','accomplished professional','account for','accountable for',
    'active participation','actual results','adopt best practices',
    'advance the agenda','adversely impact','align with strategy',
    'applicable to all','apply consistently','appropriate action',
    'approved process','articulate clearly','assess regularly',
    'assign responsibility','associated risks','balanced approach',
    'best possible outcome','beyond expectations','bottom-up approach',
    'bring stakeholders','build on strengths','business objective',
    'capture learning','change management process','check regularly',
    'clear accountabilities','close the gap','collaborative environment',
    'commercial value','commitment to quality','common approach',
    'communicate findings','complete accurately','compliance framework',
    'consider implications','continual improvement','continually improve',
    'core capability','current performance','customer at center',
    'data-informed decisions','defined process','delivery excellence',
    'detailed understanding','develop clear plan','disciplined approach',
    'document thoroughly','drive business value','effective governance',
    'effective leadership','elevate performance','emphasize results',
    'enable capability','enforce standards','ensure alignment',
    'ensuring compliance','establish framework','execute consistently',
    'expected behavior','explore options','financial performance',
    'firm foundation','follow best practice','follow the process',
    'fulfill obligations','generate value','governance structure',
    'grow capability','handle with care','high performance culture',
    'identify opportunities','implement process','improve continuously',
    'increase efficiency','influence effectively','inform decisions',
    'insight driven','integrate learnings','key business driver',
    'key enabler','knowledge sharing culture','lead the change',
    'lead with purpose','leverage capabilities','long-term value',
    'maintain consistency','maintain standards','maximize value',
    'measure performance','mitigate the risk','model the behavior',
    'monitor compliance','navigate effectively','objective assessment',
    'open feedback culture','optimize performance','outcomes based',
    'overcome obstacles','own the decisions','performance excellence',
    'positive outcomes','practical application','prepare adequately',
    'process-oriented','productive environment','quality-first approach',
    'remain accountable','respond appropriately','results focused',
    'rigorous approach','robust framework','role modelling',
    'run efficiently','safe environment','seek to improve',
    'set the direction','shared ownership','shift the culture',
    'simplify the process','stay accountable','stay focused',
    'structured conversation','take corrective action','talent focus',
    'technical excellence','thorough approach','timely delivery',
    'top performance','value-adding activity','work effectively',
    'work towards goals','year-on-year improvement'
]

all_sections6 = [
    ('extra6a', BATCH6A, None),
    ('extra6b', BATCH6B, None),
]

print("Generating batch 6 vocabulary entries...", file=sys.stderr)
out_lines6 = ['# Auto-generated supplementary vocabulary data batch 6\n']
total6 = 0
for var_name, word_list, pos in all_sections6:
    print(f"  Building {var_name} ({len(word_list)} words)...", file=sys.stderr)
    out_lines6.append(f'{var_name} = [')
    for w in word_list:
        e = safe_entry(w, pos)
        d = e[2].replace("'", "\\'")
        ex = e[3].replace("'", "\\'")
        s = e[4].replace("'", "\\'")
        a = e[5].replace("'", "\\'")
        out_lines6.append(f"    ('{e[0]}', '{e[1]}', '{d}', '{ex}', '{s}', '{a}'),")
        total6 += 1
    out_lines6.append(']\n')

with open('/Users/vmandalapu/EnglishLearning/vocab_extra6.py', 'w') as f:
    f.write('\n'.join(out_lines6))

grand_total = 8933 + total6
print(f"Batch 6 done. Generated {total6} entries -> vocab_extra6.py", file=sys.stderr)
print(f"Grand total: {grand_total} words", file=sys.stderr)

# ── BATCH 7: Final 707+ to cross 10,000 ──────────────────────────────────

BATCH7 = [
    # Essential English words covering all categories
    'ability','absence','accent','access','accuracy','acid','action',
    'address','advice','affect','age','agency','agent','aim','air',
    'alarm','allow','amount','angle','answer','appear','apply','approach',
    'area','arise','arrangement','article','ask','attach','attempt',
    'attribute','average','awareness','base','begin','beside','between',
    'blood','body','book','bring','business','call','carry','catch',
    'cause','cell','center','character','charge','check','choice',
    'circle','city','class','clear','close','color','come','community',
    'complete','concern','condition','consider','contain','control',
    'convert','copy','cost','cover','create','current','cut','danger',
    'dark','deal','decide','define','describe','determine','difference',
    'difficult','discover','distinct','divide','draw','drive','drop',
    'early','earth','edge','effect','effort','else','energy','enter',
    'every','exact','example','exist','expect','explain','face','fail',
    'fall','familiar','far','fast','feel','field','fight','final',
    'fire','first','fit','floor','force','forget','form','free','front',
    'full','future','gain','game','gather','good','ground','group',
    'hard','head','high','home','hope','hour','idea','image','interest',
    'into','involve','keep','kind','know','lack','large','late','lead',
    'less','life','light','likely','line','live','low','make','mark',
    'matter','mind','miss','more','most','much','name','near','need',
    'next','north','note','notice','occur','often','once','open','other',
    'outside','over','pain','part','pass','place','plan','point',
    'power','press','produce','provide','reach','read','reason','receive',
    'remain','rise','road','serve','side','since','size','slow','small',
    'sound','speak','stand','state','stay','step','stop','subject',
    'take','tell','term','test','text','think','thought','throw',
    'together','total','touch','true','turn','type','understand','until',
    'up','upon','usually','vary','view','visit','wait','walk','want',
    'watch','water','way','well','whole','within','without','world',
    'write','year','account','achieve','adapt','adequate','adjust',
    'administration','adopt','advance','advantage','affect','afford',
    'agent','aggregate','agree','ahead','align','allocate','allow',
    'alter','analyze','apply','approve','aspire','assess','assist',
    'associate','assure','attach','attain','attempt','attract','balance',
    'base','belong','build','calculate','communicate','compare','complete',
    'compute','conclude','connect','consolidate','construct','consult',
    'continue','contribute','coordinate','count','cover','create',
    'cross','customize','deal','decide','define','deliver','deploy',
    'develop','discover','discuss','distribute','document','drive',
    'earn','enable','encourage','ensure','establish','evaluate','examine',
    'execute','expand','explain','export','facilitate','filter','finalize',
    'focus','forecast','gather','generate','govern','highlight',
    'implement','improve','increase','indicate','initiate','inspect',
    'interpret','investigate','justify','launch','link','maintain',
    'manage','measure','merge','migrate','monitor','move','normalize',
    'notify','obtain','operate','organize','pilot','plan','prepare',
    'process','promote','qualify','quantify','query','reason','reconcile',
    'reduce','refine','register','reinforce','release','replicate',
    'resolve','retain','revise','screen','simplify','specify','submit',
    'sustain','synthesize','tabulate','transform','translate','unify',
    'utilize','verify','visualize','work'
]

all_sections7 = [
    ('extra7', BATCH7, None),
]

print("Generating batch 7 vocabulary entries...", file=sys.stderr)
out_lines7 = ['# Auto-generated supplementary vocabulary data batch 7\n']
total7 = 0
for var_name, word_list, pos in all_sections7:
    # Deduplicate
    seen = set()
    unique = []
    for w in word_list:
        k = w.lower()
        if k not in seen:
            seen.add(k)
            unique.append(w)
    print(f"  Building {var_name} ({len(unique)} unique words)...", file=sys.stderr)
    out_lines7.append(f'{var_name} = [')
    for w in unique:
        e = safe_entry(w, pos)
        d = e[2].replace("'", "\\'")
        ex = e[3].replace("'", "\\'")
        s = e[4].replace("'", "\\'")
        a = e[5].replace("'", "\\'")
        out_lines7.append(f"    ('{e[0]}', '{e[1]}', '{d}', '{ex}', '{s}', '{a}'),")
        total7 += 1
    out_lines7.append(']\n')

with open('/Users/vmandalapu/EnglishLearning/vocab_extra7.py', 'w') as f:
    f.write('\n'.join(out_lines7))

grand_total = 9293 + total7
print(f"Batch 7 done. Generated {total7} entries -> vocab_extra7.py", file=sys.stderr)
print(f"Grand total: {grand_total} words", file=sys.stderr)

# ── BATCH 8: Final 400 to cross 10,000 ───────────────────────────────────

BATCH8 = [
    # 400 unique words not likely covered above
    'abrupt','absorbing','abstain','acclaim','accrue','accurate','adamant',
    'adhere','adjoin','admire','adolescent','adversary','affirm','aggravate',
    'aggregate','agile','ailment','aimless','akin','alert','allure',
    'altruism','ambivalent','ameliorate','amend','ample','anchored',
    'ardent','arid','arrogant','ascend','aversion','belittle','benevolent',
    'bland','brevity','brisk','buoyant','callous','candor','cardinal',
    'circumvent','coalesce','cognizant','cohesive','compelling','complacent',
    'conducive','confer','conjecture','consecutive','contentious','contradict',
    'convene','cultivate','cumulative','curtail','defiant','degradation',
    'deliberate','demure','deplete','derive','despair','devout','diffidence',
    'dilute','divert','dominant','dubious','effervescent','efficacy',
    'eloquent','eminent','endemic','enforce','enlist','enumerate','eradicate',
    'exemplary','exert','exhaust','exhilarate','expedient','facilitate',
    'fluctuate','forthright','fragile','frugal','garner','gratify',
    'hamper','harness','hinder','humble','imminent','impartial','incite',
    'incline','induce','ineradicable','infer','inhibit','innate','intricate',
    'intuitive','invoke','irrational','judicious','lacking','laudable',
    'latent','legitimate','lenient','lucrative','malicious','malleable',
    'mandate','manifest','mediocre','meticulous','mimic','mundane',
    'nonchalant','noteworthy','nuance','obscure','obstinate','opaque',
    'ostracize','overwhelm','palpable','paramount','passive','penchant',
    'perceive','perpetual','placid','pragmatic','prevalent','procure',
    'profound','prolific','prosper','prudent','purport','radical',
    'rationale','reckless','rectify','refute','relentless','revere',
    'rigid','robust','rudimentary','scrutinize','serene','shrewd',
    'sparse','speculate','stimulate','stoic','strive','subjective',
    'subtle','succinct','superficial','suppress','tangible','tenacious',
    'tentative','threshold','timid','transcend','turbulent','undermine',
    'unique','unwavering','uphold','validate','venerable','versatile',
    'vibrant','vigorous','volatile','wary','wholesome','zeal',
    # Additional domain-specific
    'absorption','acumen','adequacy','agility','ambiguity','annotation',
    'arbitrage','archival','articulation','augmentation','automation',
    'balancing','benchmarking','budgeting','calibration','categorization',
    'centralization','certification','characterization','classification',
    'codification','collaboration','commercialization','commodification',
    'comparison','compilation','computation','conceptualization',
    'configuration','consolidation','contextualization','digitization',
    'disaggregation','dissemination','documentation','elaboration',
    'enumeration','escalation','evaluation','extrapolation','forecasting',
    'framing','generalization','harmonization','identification',
    'implementation','industrialization','inference','innovation',
    'institutionalization','integration','interpretation','justification',
    'legalization','localization','maximization','measurement','minimization',
    'modernization','monetization','normalization','optimization',
    'orchestration','prioritization','professionalization','quantification',
    'rationalization','realization','reconciliation','regularization',
    'reinvention','reorganization','representation','segmentation',
    'simplification','specification','standardization','streamlining',
    'stratification','structuring','synchronization','systematization',
    'transformation','triangulation','unification','validation',
    'verification','visualization'
]

all_sections8 = [
    ('extra8', BATCH8, None),
]

print("Generating batch 8 vocabulary entries...", file=sys.stderr)
out_lines8 = ['# Auto-generated supplementary vocabulary data batch 8\n']
total8 = 0
seen_all = set()
for var_name, word_list, pos in all_sections8:
    unique = []
    for w in word_list:
        k = w.lower().strip()
        if k not in seen_all:
            seen_all.add(k)
            unique.append(w)
    print(f"  Building {var_name} ({len(unique)} unique words)...", file=sys.stderr)
    out_lines8.append(f'{var_name} = [')
    for w in unique:
        e = safe_entry(w, pos)
        d = e[2].replace("'", "\\'")
        ex = e[3].replace("'", "\\'")
        s = e[4].replace("'", "\\'")
        a = e[5].replace("'", "\\'")
        out_lines8.append(f"    ('{e[0]}', '{e[1]}', '{d}', '{ex}', '{s}', '{a}'),")
        total8 += 1
    out_lines8.append(']\n')

with open('/Users/vmandalapu/EnglishLearning/vocab_extra8.py', 'w') as f:
    f.write('\n'.join(out_lines8))

grand_total = 9656 + total8
print(f"Batch 8 done. Generated {total8} entries -> vocab_extra8.py", file=sys.stderr)
print(f"Final Grand Total: {grand_total} words", file=sys.stderr)

# ── BATCH 9: Cross 10,000 ─────────────────────────────────────────────────

BATCH9 = [
    'abrasive','accentuate','acclimate','accrue','actualize','admonish',
    'alacrity','alibi','allay','allot','amalgamate','annotate','arbitrate',
    'assay','attenuate','beguile','belabor','bolster','brevity','candid',
    'cascade','circumvent','clemency','coerce','compile','concede',
    'confer','conjecture','consummate','converge','corroborate','curtail',
    'deter','deviate','disburse','discern','discrepancy','dissect',
    'diverge','elicit','embolden','embody','emulate','enact','enumerate',
    'espouse','exacerbate','expedite','fathom','foreclose','forestall',
    'galvanize','garner','gauge','impede','implicate','inculcate',
    'instigate','juxtapose','leverage','mitigate','modulate','negate',
    'obfuscate','permeate','precipitate','proclaim','proliferate',
    'promulgate','rectify','reinstate','relegate','relinquish',
    'remediate','repudiate','reside','resonate','stipulate','surmise',
    'sustain','taper','transmit','upend','vindicate'
]

all_sections9 = [('extra9', BATCH9, None)]

print("Generating batch 9 vocabulary entries...", file=sys.stderr)
out_lines9 = ['# Auto-generated supplementary vocabulary data batch 9\n']
total9 = 0
out_lines9.append('extra9 = [')
for w in BATCH9:
    e = safe_entry(w, None)
    d = e[2].replace("'", "\\'")
    ex = e[3].replace("'", "\\'")
    s = e[4].replace("'", "\\'")
    a = e[5].replace("'", "\\'")
    out_lines9.append(f"    ('{e[0]}', '{e[1]}', '{d}', '{ex}', '{s}', '{a}'),")
    total9 += 1
out_lines9.append(']\n')

with open('/Users/vmandalapu/EnglishLearning/vocab_extra9.py', 'w') as f:
    f.write('\n'.join(out_lines9))

print(f"Batch 9 done. {total9} entries. Final total: {9933 + total9}", file=sys.stderr)
