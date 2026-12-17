from datetime import date

from pydantic_evals import Dataset

from api.search.schemas import SearchResult
from relevance.api.models import DocumentsRequest, Filter, SearchResponse
from relevance.evaluators.graded import NDCG, Judgments
from relevance.suites.documents.common import (
    JUDGED_ON,
    MSM,
    label_filters,
    published_between,
)


def request(
    query: str,
    labels: list[str] = [],
    published: Filter = published_between(date(1900, 1, 1), JUDGED_ON),
) -> DocumentsRequest:
    return DocumentsRequest(
        query=query,
        filters=Filter.and_(
            published,
            *label_filters(
                "category::Global Stocktake",
                "category::Law",
                "category::Multilateral Climate Fund project",
                "category::Policy",
                "category::Report",
                "category::UN submission",
            ),
            *label_filters(*labels),
        ),
        page_size=20,
        msm=MSM,
    )


dataset = Dataset[DocumentsRequest, SearchResponse[SearchResult], dict[str, str]](
    name="documents_cpr",
    cases=[],
)

dataset.add_case(
    name="national communication",
    inputs=request("national communication"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.19.0": "Albania National Communication. NC4",
                    "UNFCCC.family.33.0": "Angola National Communication. NC2",
                    "UNFCCC.family.i00003908.n0000": "Antigua and Barbuda National Communication. NC4",
                    "UNFCCC.family.150.0": "Bolivia National Communication. NC3",
                    "UNFCCC.family.166.0": "Brazil National Communication. NC4",
                    "UNFCCC.family.185.0": "Burundi National Communication. NC3",
                    "UNFCCC.family.229.0": "Chad National Communication. NC3",
                    "UNFCCC.family.i00000904.n0000": "Chile Biennial Transparency Report. BTR1; National Communications. NC5",
                    "UNFCCC.family.i00007897.n0000": "Colombia Biennial Transparency Report. BTR2; National Communications. NC4",
                    "UNFCCC.family.352.0": "Costa Rica National Communication. NC4",
                    "UNFCCC.family.363.0": "Cuba National Communication. NC3",
                    "UNFCCC.family.i00007461.n0000": "Côte d'Ivoire National Communication. NC4",
                    "UNFCCC.family.i00000845.n0000": "Ecuador Biennial Transparency Report. BTR1; National Communication. NC5",
                    "UNFCCC.family.506.0": "Finland National Communication. NC8",
                    "UNFCCC.family.538.0": "Gambia National Communication. NC 3",
                    "UNFCCC.family.i00006636.n0000": "Guinea-Bissau National Communication. NC4",
                    "UNFCCC.family.602.0": "Honduras National Communication. NC3",
                    "UNFCCC.family.i00003819.n0000": "India National Communication. NC3",
                    "UNFCCC.family.637.0": "Indonesia National Communication. NC3",
                    "UNFCCC.family.i00008196.n0000": "Libya National Communication. NC1",
                    "UNFCCC.family.i00008231.n0000": "Mauritania National Communication. NC5",
                    "UNFCCC.family.i00007781.n0000": "Mexico National Communication. NC7",
                    "UNFCCC.family.i00004417.n0000": "Moldova National Communication. NC5",
                    "UNFCCC.family.i00000686.n0000": "Montenegro Biennial Transparency Report. BTR1; National Communications. NC4",
                    "UNFCCC.family.862.0": "Mozambique National Communication. NC2",
                    "UNFCCC.family.i00007652.n0000": "Nauru National Communication. NC3",
                    "UNFCCC.family.932.0": "New Zealand National Communication. NC8; Adaptation Communication. AC2",
                    "UNFCCC.family.i00003286.n0000": "Pakistan National Communication. NC3",
                    "UNFCCC.family.i00005557.n0000": "Palau National Communication. NC3",
                    "UNFCCC.family.i00008417.n0000": "Panama National Communication. NC4",
                    "UNFCCC.family.i00001689.n0000": "Paraguay National Communication. NC4",
                    "UNFCCC.family.i00001086.n0000": "Peru National Communication. NC4",
                    "UNFCCC.family.i00004946.n0000": "Qatar National Communication. NC2",
                    "UNFCCC.family.1071.0": "Romania National Communication. NC7",
                    "UNFCCC.family.1101.0": "Samoa National Communication. NC 2",
                    "UNFCCC.family.1164.0": "South Africa National Communication. NC3",
                    "UNFCCC.family.1176.0": "Spain National Communication. NC7",
                    "UNFCCC.family.1318.0": "Tajikistan National Communication. NC 4",
                    "UNFCCC.family.i00006775.n0000": "Thailand National Communication. NC4; Adaptation Communication AC1",
                    "UNFCCC.family.i00000076.n0000": "Uruguay National Communication. NC6",
                    "UNFCCC.family.1564.0": "Uzbekistan National Communication. NC3",
                },
                two={
                    "UNFCCC.family.32.0": "Angola National Communication. NC1",
                    "UNFCCC.family.i00002936.n0000": "Brazil National Communication. NC3",
                    "UNFCCC.family.i00003089.n0000": "Chile National Communication. NC2",
                    "UNFCCC.family.i00003092.n0000": "Chile National Communication. NC3",
                    "UNFCCC.family.236.0": "Chile National Communication. NC4",
                    "UNFCCC.family.i00003124.n0000": "Colombia National Communication. NC1",
                    "UNFCCC.family.312.0": "Colombia National Communication. NC3",
                    "UNFCCC.family.i00003325.n0000": "Ecuador National Communication. NC2",
                    "UNFCCC.family.403.0": "Ecuador National Communication. NC3",
                    "UNFCCC.family.i00003726.n0000": "Honduras National Communication. NC2",
                    "UNFCCC.family.630.0": "India National Communication. NC2",
                    "UNFCCC.family.825.0": "Mexico Biennial Update Report. BUR2; National Communication. NC6",
                    "UNFCCC.family.i00004508.n0000": "Montenegro National Communication. NC2",
                    "UNFCCC.family.931.0": "New Zealand National Communication. NC7; Adaptation Communication. AC1",
                    "UNFCCC.family.998.0": "Panama National Communication. NC3",
                    "UNFCCC.family.1011.0": "Paraguay National Communication. NC3",
                    "GEF.family.4794.0": "Umbrella Programme for National Communication to the UNFCCC",
                    "UNFCCC.family.1558.0": "Uruguay National Communication. NC5",
                },
                one={
                    "UNFCCC.family.203.0": "Cameroon National Communication. NC2",
                    "UNFCCC.family.700.0": "Kazakhstan. National Communication. NC2",
                    "UNFCCC.family.857.0": "Morocco National Communication. NC4",
                    "UNFCCC.family.i00004668.n0000": "New Zealand National Communication. NC1",
                    "GEF.family.858.0": "Republic of Palau Enabling Activity to Prepare its First National Communication and National Implementation Strategy in Response to its Obli",
                    "UNFCCC.family.1603.0": "Zimbabwe National Communication. NC4",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="argentina LT-LEDS",
    inputs=request("argentina LT-LEDS"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.i00002621.n0000": "Argentina's Long-Term Low-Emission Development Strategy. LT-LEDS1",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="nz",
    inputs=request("nz"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.rtl_57.0": "Aotearoa New Zealand's First National Adaptation Plan",
                    "CCLW.family.1513.0": "Climate Change Response (Zero Carbon) Amendment Act (amending the Climate Change Response Act 2002)",
                    "CCLW.family.rtl_58.0": "Emissions Budgets for 2022 to 2025, 2026 to 2030 and 2031 to 2035",
                    "UNFCCC.family.i00000664.n0000": "New Zealand Biennial Transparency Report. BTR1; Adaptation Communication. AC3",
                    "UNFCCC.family.1320.0": "New Zealand Long-term low greenhouse gas emission development strategies. LT-LEDS1",
                    "UNFCCC.family.i00001119.n0000": "New Zealand National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00000489.n0000": "New Zealand Nationally Determined Contribution. NDC3.0",
                    "CPR.family.i00007546.n0000": "New Zealand's second emissions reduction plan 2026-30",
                },
                two={
                    "CCLW.family.10553.0": "2019 Hydrogen Green Paper ‘A vision for hydrogen in New Zealand’",
                    "ICCN.family.i00000078.n0000": "2026 Progress report: National adaptation plan - New Zealand Climate Change Commission",
                    "CCLW.family.10538.0": "Aotearoa New Zealand's First Emissions Reduction Plan (ERP)",
                    "CCLW.family.rtl_59.0": "Climate Emergency Response Fund",
                    "CCLW.family.1512.0": "Forests Amendment Act 2004",
                    "CPR.family.i00006804.n0000": "Low Emissions Heavy Vehicle Fund",
                    "ICCN.family.i00000075.n0000": "Monitoring report: Emissions reduction 2026 - New Zealand Climate Change Commission",
                    "UNFCCC.family.1766.0": "New Zealand - Submission on the output of the first Global Stocktake",
                    "UNFCCC.family.i00007215.n0000": "New Zealand 7th National Report. NR7 (2026)",
                    "UNFCCC.family.930.0": "New Zealand Biennial Report. BR5",
                    "CCLW.family.9207.0": "New Zealand Energy and Efficiency Conservation Strategy 2017-2022",
                    "UNFCCC.family.i00007687.n0000": "New Zealand National Biodiversity Strategy and Action Plan. NBSAP (2020)",
                    "UNFCCC.family.932.0": "New Zealand National Communication. NC8; Adaptation Communication. AC2",
                    "UNFCCC.family.i00007618.n0000": "New Zealand National Inventory Report (NIR). 2026",
                    "UNCDB.family.NZL.n0000": "New Zealand National Targets. GBF-NT",
                    "UNFCCC.family.926.0": "New Zealand Nationally Determined Contribution. NDC1 (Updated submission)",
                    "UNFCCC.family.934.0": "New Zealand’s Fast-Start Finance",
                    "CCLW.family.1509.0": "Sustainable Land Management and Climate Change Plan of Action",
                    "CCLW.family.9203.0": "Wellbeing budget",
                },
                one={
                    "ICCN.family.i00000002.n0000": "Monitoring report: Emissions reduction Assessing progress towards meeting Aotearoa New Zealand’s emissions budgets and the 2050 target",
                    "UNFCCC.family.933.0": "New Zealand Adaptation Communication. AC1",
                    "UNFCCC.family.i00004648.n0000": "New Zealand Biennial Report. BR1",
                    "UNFCCC.family.i00004674.n0000": "New Zealand Biennial Report. BR2",
                    "UNFCCC.family.i00004644.n0000": "New Zealand Biennial Report. BR3",
                    "UNFCCC.family.929.0": "New Zealand Biennial Report. BR4",
                    "UNFCCC.family.i00004668.n0000": "New Zealand National Communication. NC1",
                    "UNFCCC.family.i00004671.n0000": "New Zealand National Communication. NC2",
                    "UNFCCC.family.i00004664.n0000": "New Zealand National Communication. NC3",
                    "UNFCCC.family.i00004660.n0000": "New Zealand National Communication. NC4",
                    "UNFCCC.family.i00004656.n0000": "New Zealand National Communication. NC5",
                    "UNFCCC.family.i00004652.n0000": "New Zealand National Communication. NC6",
                    "UNFCCC.family.931.0": "New Zealand National Communication. NC7; Adaptation Communication. AC1",
                    "UNFCCC.family.927.0": "New Zealand National Inventory Report (NIR). 2021",
                    "UNFCCC.family.928.0": "New Zealand National Inventory Report (NIR). 2022",
                    "UNFCCC.family.i00001990.n0000": "New Zealand National Inventory Report (NIR). 2023",
                    "UNFCCC.family.i00002306.n0000": "New Zealand National Inventory Report (NIR). 2025",
                    "UNFCCC.family.i00005436.n0000": "New Zealand National Report. NR6 (2019)",
                    "UNFCCC.family.i00000354.n0000": "New Zealand. 2024 National Inventory Report (NIR)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="erp",
    inputs=request("erp"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10517.0": "2030 emissions reduction plan - Canada’s Next Steps for Clean Air and a Strong Economy",
                    "CPR.family.i00007546.n0000": "New Zealand's second emissions reduction plan 2026-30",
                },
                two={
                    "ICCN.family.i00000047.n0000": "2025 Progress Report on Canada's 2030 Emissions Reduction Plan",
                    "CCLW.family.10538.0": "Aotearoa New Zealand's First Emissions Reduction Plan (ERP)",
                    "CCLW.family.10328.0": "Australia's long term emissions reduction plan : A whole-of-economy Plan to achieve net zero emissions by 2050",
                    "ICCN.family.i00000002.n0000": "Monitoring report: Emissions reduction Assessing progress towards meeting Aotearoa New Zealand’s emissions budgets and the 2050 target",
                    "CCLW.family.i00009341.n0000": "Sector Emissions Reduction Plans: Agriculture and Land",
                    "CCLW.family.i00009338.n0000": "Sector Emissions Reduction Plans: Electricity and energy",
                    "CCLW.family.i00009359.n0000": "Sector Emissions Reduction Plans: Resources",
                },
                one={
                    "CCLW.family.i00006617.n0000": "National Emissions Reduction Programme (NERP)",
                    "CCLW.family.10410.0": "14th Five Year Plan: Energy Conservation Emissions Reduction Work Plan (2021-2025)",
                    "GEF.family.11978.0": "Adaptation Innovation through Emissions Reductions Traditional Fire Management",
                    "UNFCCC.family.87.0": "Australia's Long-Term Low-Emission Development Strategy. LT-LEDS1",
                    "CCLW.family.10113.0": "Canadian Net-Zero Emissions Accountability Act",
                    "CCLW.family.i00004349.n0000": "Decarbonising Transport Action Plan 2022–25",
                    "CCLW.family.i00008962.n0000": "Decision 1693/QD-BNN-KHCN approving the Greenhouse Gas Emission Reduction Plan (including the methane emission reduction plan) in Agricultur",
                    "CCLW.family.i00008189.n0000": "Emissions Reduction Advancement Program",
                    "CCLW.family.i00008186.n0000": "Emissions Reduction Fund – Onshore Program",
                    "ICCN.family.i00000075.n0000": "Monitoring report: Emissions reduction 2026 - New Zealand Climate Change Commission",
                    "CCLW.family.i00009091.n0000": "National Emission Reduction Programme",
                    "CCLW.family.i00010617.n0000": "OGA Plan on Emissions Reduction",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="United Kingdom Nationally Determined Contribution. NDC3.0",
    inputs=request("United Kingdom Nationally Determined Contribution. NDC3.0"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.i00000492.n0000": "United Kingdom Nationally Determined Contribution. NDC3.0",
                },
                two={
                    "UNFCCC.family.1522.0": "United Kingdom Nationally Determine Contribution. NDC1 (Updated to 2030)",
                },
                one={
                    "UNFCCC.family.1521.0": "United Kingdom Nationally Determined Contribution. NDC1 (Updated Submission, 2020)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="colombia BTR",
    inputs=request("colombia BTR"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.i00007897.n0000": "Colombia Biennial Transparency Report. BTR2; National Communications. NC4",
                },
                two={
                    "UNFCCC.family.i00000892.n0000": "Colombia Biennial Transparency Report. BTR1",
                },
                one={
                    "UNFCCC.family.311.0": "Colombia Biennial Update Report. BUR3",
                    "GEF.family.11492.0": 'First Biennial Transparency Report “BTRI” and "BTR II/Fourth National Communication”',
                    "UNFCCC.family.1365.0": "Technical analysis of the second biennial update report of Colombia submitted on 28 December 2018. Summary report by the team of technical experts",
                    "UNFCCC.family.1747.0": "Technical analysis of the third biennial update report of Colombia submitted on 14 January 2022. Summary report by the team of technical experts.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="united kingdom NDC",
    inputs=request("united kingdom NDC"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.i00000492.n0000": "United Kingdom Nationally Determined Contribution. NDC3.0",
                },
                two={
                    "UNFCCC.family.1522.0": "United Kingdom Nationally Determine Contribution. NDC1 (Updated to 2030)",
                },
                one={
                    "ICCN.family.i00000038.n0000": "Progress in reducing emissions – 2025 report to Parliament",
                    "ICCN.family.i00000081.n0000": "Progress Report in Reducing Emissions 2026 report to Parliament - UK Climate Change Committee",
                    "CCLW.family.i00009673.n0000": "The Sixth Carbon Budget",
                    "UNFCCC.family.1767.0": "The United Kingdom of Great Britain and Northern Ireland’s submission to the United Nations Framework Convention on Climate Change on elemen",
                    "UNFCCC.family.1848.0": "The United Kingdom of Great Britain and Northern Ireland’s submission to the United Nations Framework Convention on Climate Change on the ap",
                    "UNFCCC.family.1506.0": "UK Net Zero Strategy: Build Back Greener",
                    "UNFCCC.family.1519.0": "United Kingdom Adaptation Communication. AC1",
                    "UNFCCC.family.1520.0": "United Kingdom Adaptation Communication. AC1",
                    "UNFCCC.family.i00000535.n0000": "United Kingdom Biennial Transparency Report. BTR1",
                    "UNFCCC.family.1521.0": "United Kingdom Nationally Determined Contribution. NDC1 (Updated Submission, 2020)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="loss & damage finance",
    inputs=request("loss & damage finance"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.1262.0": "Submission to the First Global Stocktake The current state of play on financing loss and damage",
                    "GEF.family.11055.0": "Vulnerable Twenty Group funding programme to leverage adaptation by averting and minimizing impacts of climate change",
                },
                two={
                    "UNFCCC.family.338.0": "Constituted Body GST synthesis report: WIM ExCom Synthesis report for the technical assessment component of the first GST",
                    "UNFCCC.family.1715.0": "iGST submission: Negotiator Briefing: A Needs-Based Approach to Loss and Damage",
                    "UNFCCC.family.1796.0": "Loss and Damage Collaboration - Views from parties and non-party stakeholders on the elements for the consideration of outputs component tak",
                    "UNFCCC.family.i00000431.n0000": "Review of the Warsaw International Mechanism on Loss and Damage. Submission by G77",
                    "UNFCCC.family.1641.0": "Submission by the Climate Equity Reference Project Canada (CERP) - Can climate change fuelled loss and damage ever be fair?",
                    "UNFCCC.family.1437.0": "The institutional ecosystem for loss and damage - Centre for Climate and Energy Solutions C2ES",
                    "CCLW.family.i00005232.n0000": "Vanuatu Loss and Damage Policy",
                },
                one={
                    "GCF.family.FP281.29710": "Direct Financing for Communities and Businesses to Respond to Climate Change in the Cook Islands",
                    "UNFCCC.family.1720.0": "Finance in the GST technical annex and high-level outcome at COP28: independent Global Stocktake, Finance Working Group TD1.3 submission",
                    "UNFCCC.family.i00008196.n0000": "Libya National Communication. NC1",
                    "CCLW.family.10313.0": "Mujib Climate Prosperity Plan 2022-2041",
                    "CCLW.family.i00007481.n0000": "National Climate Finance Strategy 2025-2030",
                    "CCLW.family.i00005054.n0000": "Resolution 153/2018 on Losses and Damages in Disasters",
                    "CCLW.family.i00004763.n0000": "Resolution No. 143/2015 on the accounting of loss and damage in the event of a disaster",
                    "CCLW.family.i00000432.n0000": "The Netherlands' Global Climate Strategy (Internationale Klimaatstrategie)",
                    "UNFCCC.family.i00004847.n0000": "Vanuatu Nationally Determined Contribution. NDC3.0",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="ivory coast",
    inputs=request("ivory coast"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.i00000886.n0000": "Côte d'Ivoire Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00008190.n0000": "Côte d'Ivoire National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00007461.n0000": "Côte d'Ivoire National Communication. NC4",
                    "UNFCCC.family.i00006082.n0000": "Côte d'Ivoire Nationally Determined Contribution. NDC3.0",
                    "CCLW.family.i00006721.n0000": "Law No. 2023-900 of 23 November 2023 establishing the Environmental Code",
                    "CCLW.family.i00006715.n0000": "Law No. 2025-528 of 25 June 2025 on combating climate change",
                },
                two={
                    "CCLW.family.9166.0": "Capacity building for Disaster Risk Reduction in Cote d'Ivoire 2016-2020",
                    "CCLW.family.10338.0": "Constitution of Côte d’Ivoire",
                    "UNFCCC.family.i00000038.n0000": "Côte d'Ivoire Biennial Update Reports. BUR2",
                    "UNFCCC.family.i00007050.n0000": "Côte d'Ivoire National Biodiversity Strategy and Action Plan. NBSAP (2026)",
                    "UNFCCC.family.i00003251.n0000": "Côte d'Ivoire National Communication. NC1",
                    "UNFCCC.family.354.0": "Côte d'Ivoire National Communication. NC3",
                    "UNFCCC.family.910.0": "Côte d'Ivoire Nationally Determined Contribution. NDC",
                    "GEF.family.11093.0": "Côte d'Ivoire Net-Zero Nature-Positive Integrated Program",
                    "UNFCCC.family.i00006175.n0000": "Côte d’Ivoire Country Report. CR (2022)",
                    "CCLW.family.4070.0": "Decree no. 2012-1049 (creating the National Commission for the reduction of greenhouse gas emissions from deforestation and forest degradation)",
                    "CIF.family.XFIPDG211A.0": "Dedicated Grant Mechanism for Cote D'Ivoire",
                    "GCF.family.FP304.28640": "Enhancing Sustainable Land Management and Climate-Resilient Agri-food Systems in Côte d'Ivoire (LARACI)",
                    "UNFCCC.family.461.0": "Facilitative sharing of views record - BUR1 Cote d'Ivoire",
                    "AF.family.AF00000121.0": "Improved Resilience of Coastal Communities in Côte d’Ivoire and Ghana",
                    "AF.family.AF00000222.0": "Increasing Rural Communities’ Adaptive Capacity and Resilience to Climate Change in Bandama Basin in Côte d’Ivoire",
                    "GEF.family.10302.0": "Integrated, Sustainable and Low Emissions Transport in Côte d’Ivoire",
                    "GEF.family.11042.0": "Integration of electric mobility with renewable energy in peri-urban and rural areas around cities in Côte d'Ivoire",
                    "CCLW.family.4954.0": "Law No. 2015-537 (Agricultural Guidance of Cote d'Ivoire)",
                    "CCLW.family.8151.0": "National Climate Change Program (PNCC)",
                    "CCLW.family.10758.0": "National Development Plan (PND) 2021-2025",
                    "CCLW.family.10747.0": "National Short-Lived Climate Pollutant (SLCP) Action Plan for Cote d'Ivoire",
                    "CCLW.family.8152.0": "National Strategy for Fight against Climate Change 2015-2020",
                    "CCLW.family.10759.0": "National strategy for the preservation, rehabilitation and extension of forests in ivory coast (SNPREF)",
                    "GCF.family.SAP015.22670": "Promoting zero-deforestation cocoa production for reducing emissions in Côte d’Ivoire (PROMIRE)",
                    "CCLW.family.3001.0": "Strategic Development Plan 2011-2030 (updated by the National Energy Seminar synthesis report)",
                    "AF.family.AF00000294.0": "Strengthen the Resilience of Smallholder Farmers to the Effects of Climate Change through the Adoption of Proven Innovative Technologies and",
                    "GEF.family.9828.0": "Strengthening the Transparency System for Enhanced Climate Action in Côte d’Ivoire",
                    "CIF.family.XFIPTAF02A.0": "TAF: Technical preparatory studies for the creation of a Green Bank / Facility to mobilise resources (public and private) to finance the ene",
                    "GEF.family.4071.0": "TT-Pilot (GEF-4): Construction of 1000 Ton per day Municipal Solid Wastes Composting Unit in AKOUEDO Abidjan",
                    "GCF.family.SAP028.25310": "Women-Adapt: Enhancing the climate change adaptive capacity of smallholder farmer communities in the Poro Region, focusing on vulnerable wom",
                },
                one={
                    "GCF.family.FP212.27280": "&Green Fund: Investing in Inclusive Agriculture and Protecting Forests",
                    "GCF.family.FP252.29820": "Acumen Resilient Agriculture Fund II",
                    "GCF.family.FP198.22300": "CATALI.5°T Initiative: Concerted Action To Accelerate Local I.5° Technologies – Latin America and West Africa",
                    "GCF.family.FP276.28910": "GCF's investment into the Global Green Bond Initiative (GGBI) (previously known as Green and Resilience Debt Platform (GRDP)",
                    "GCF.family.FP254.29170": "GCF-IFC Scaling Resilient Water Infrastructure (RWI) Facility",
                    "GCF.family.FP183.24800": "Inclusive Green Financing Initiative (IGREENFIN I): Greening Agricultural Banks & the Financial Sector to Foster Climate Resilient, Low Emis",
                    "AF.family.AF00000122.0": "Integrating Flood and Drought Management and Early Warning for Climate Change Adaptation in the Volta Basin (Benin, Burkina Faso, Côte d’Ivo",
                    "GCF.family.FP210.27620": "KawiSafi II",
                    "GCF.family.FP247.24470": "Local Climate Adaptive Living Facility Plus (LoCAL+) – West Africa (Burkina Faso, Ivory Coast, Mali and Niger)",
                    "GCF.family.FP263.29740": "Mirova Sustainable Land Fund 2",
                    "GEF.family.11960.0": "Nature for Cooling Challenge (NCC)",
                    "GCF.family.FP092.17150": "Programme for integrated development and adaptation to climate change in the Niger Basin (PIDACC/NB)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="czech republic",
    inputs=request("czech republic"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00006630.n0000": "Act 383/2012 Coll. on conditions for trading of emission allowances, last amended by Act No. 481/2024 Coll.",
                    "CCLW.family.8705.0": "Adaptation strategy to climate change in the Czech Republic",
                    "CCLW.family.8657.0": "Climate Protection Policy",
                    "UNFCCC.family.i00000868.n0000": "Czechia Biennial Transparency Report. BTR1",
                    "CCLW.family.i00004168.n0000": "Czechia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00002796.n0000": "State Environmental Policy of the Czech Republic 2030 with outlook to 2050",
                },
                two={
                    "CCLW.family.i00006617.n0000": "National Emissions Reduction Programme (NERP)",
                    "CCLW.family.i00006611.n0000": "Strategic Framework Czech Republic 2030",
                    "CCLW.family.1143.0": "Act No. 201/2012 Coll. - Air Protection Act",
                    "CCLW.family.i00006682.n0000": "Action Plan for the Development of Carbon Dioxide Capture Utilization and Storage (CCUS)",
                    "CCLW.family.i00006666.n0000": "CAP Strategic Plan (2023-2027)",
                    "UNFCCC.family.302.0": "Climate Protection Policy of the Czech Republic. Executive Summary 2017",
                    "CCLW.family.i00006670.n0000": "Czech Wood Policy",
                    "UNFCCC.family.i00007399.n0000": "Czechia 7th National Report. NR7 (2026)",
                    "UNFCCC.family.i00006178.n0000": "Czechia Country Report. CR (2022)",
                    "UNFCCC.family.i00006691.n0000": "Czechia National Biodiversity Strategy and Action Plan. NBSAP (2025)",
                    "UNFCCC.family.i00001448.n0000": "Czechia National Communication. NC8; Biennial Report. BR5",
                    "CCLW.family.9498.0": "Czechia National Energy and Climate Plan (NECP). 2021-2030",
                    "UNFCCC.family.i00007602.n0000": "Czechia National Inventory Report (NIR). 2026",
                    "UNCDB.family.CZE.n0000": "Czechia National Targets. GBF-NT",
                    "CCLW.family.10495.0": "Czechia's recovery and resilience plan",
                    "CCLW.family.i00006686.n0000": "Development Cooperation Strategy of the Czech Republic 2018-2030",
                    "CCLW.family.i00002791.n0000": "National Climate Change Adaptation Action Plan 2021-2025",
                    "CCLW.family.i00006614.n0000": "National Reform Programme",
                    "CCLW.family.i00006652.n0000": "Operational Programme Environment 2021-2027",
                    "CPR-CZE-1905-7607c015d13294e0d1a7cddeb2f14019-policy": "Regional Development Strategy",
                    "CCLW.family.i00006642.n0000": "State Energy Policy (SEP)",
                    "CCLW.family.11068.0": "Transport Policy of the Czech Republic for 2021 – 2027 with the Prospect of 2050",
                    "CCLW.family.i00006620.n0000": "Waste Management Plan for 2025 - 2035",
                },
                one={
                    "UNFCCC.family.i00003221.n0000": "Czechia Biennial Report. BR2",
                    "UNFCCC.family.372.0": "Czechia Biennial Report. BR3; National Communication. NC7",
                    "UNFCCC.family.373.0": "Czechia Biennial Report. BR4",
                    "UNFCCC.family.i00003225.n0000": "Czechia National Communication. NC2",
                    "UNFCCC.family.i00003228.n0000": "Czechia National Communication. NC3",
                    "UNFCCC.family.i00003232.n0000": "Czechia National Communication. NC4",
                    "UNFCCC.family.i00003236.n0000": "Czechia National Communication. NC5",
                    "UNFCCC.family.i00003217.n0000": "Czechia National Communication. NC6; Biennial Report. BR1",
                    "UNFCCC.family.i00003248.n0000": "Czechia National Inventory Report (NIR). 2018",
                    "UNFCCC.family.i00003244.n0000": "Czechia National Inventory Report (NIR). 2019",
                    "UNFCCC.family.i00003240.n0000": "Czechia National Inventory Report (NIR). 2020",
                    "UNFCCC.family.i00001918.n0000": "Czechia National Inventory Report (NIR). 2023",
                    "UNFCCC.family.i00002475.n0000": "Czechia National Inventory Report (NIR). 2024",
                    "UNFCCC.family.i00002182.n0000": "Czechia National Inventory Report (NIR). 2025",
                    "UNFCCC.family.370.0": "Czechia. 2021 National Inventory Report (NIR)",
                    "UNFCCC.family.371.0": "Czechia. 2022 National Inventory Report (NIR)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="climate finance",
    inputs=request(
        query="climate finance",
        labels=["concept::Q1343"],
    ),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.9568.0": "Climate Change Financing Framework",
                    "CCLW.family.i00004884.n0000": "Climate Change Financing Framework - A Road Map to Systematically Strengthen Climate Change Mainstreaming into Planning and Budgeting",
                    "CCLW.family.10369.0": "Climate Investment Programme - Operational Framework for Managing and Accessing Climate Finance in the Kyrgyz Republic",
                    "UNFCCC.family.i00000308.n0000": "Doubling the collective provision of climate finance for adaptation to developing country Parties from 2019 levels by 2025. Report by develo",
                    "CCLW.family.i00000799.n0000": "Fiji National Climate Finance Strategy (2022)",
                    "GCF.family.FP253.29790": "Greening Financial Systems: Delivering Climate Finance for All",
                    "UNFCCC.family.1608.0": "iGST submission: Negotiator Briefing: A Needs-Based Approach to Climate Finance",
                    "CCLW.family.rtl_29.0": "International Climate Finance Strategy 2023",
                    "CCLW.family.9973.0": "National Climate Finance Strategy",
                    "CCLW.family.i00001228.n0000": "National Climate Finance Strategy 2021-2030",
                    "CCLW.family.i00007481.n0000": "National Climate Finance Strategy 2025-2030",
                    "CCLW.family.i00007535.n0000": "National Climate Finance Strategy of Belize 2021-2026",
                    "CCLW.family.8839.0": "National Policy on Climate Finance",
                    "CCLW.family.i00005667.n0000": "National Strategic Framework to Mobilize International Climate Finance to Address Climate Change in the Maldives 2020-2024",
                    "CPR.family.i00000019.n0000": "National Strategy for International Climate Financing",
                    "CCLW.family.i00009010.n0000": "Rwanda's Climate and Nature Finance Strategy (CNFS) 2024-2030",
                    "CCLW.family.i00002435.n0000": "Spanish strategy for International Climate Finance",
                    "CCLW.family.i00001854.n0000": "Supreme Decree 5264, establishing guidelines for the management and access to climate finance",
                    "GEF.family.9309.0": "The Climate Finance Aggregation for Developing Countries",
                    "UNFCCC.family.1434.0": "The global stocktake: an opportunity for ambition. Climate Finance Landscape Analysis: Themes and Trends. Center for Climate and Energy Solu",
                },
                two={
                    "GCF.family.FP105.20390": "BOAD Climate Finance Facility to Scale Up Solar Energy Investments in Francophone West Africa LDCs",
                    "GCF.family.FP228.27310": "Cambodian Climate Financing Facility",
                    "GCF.family.FP082.19920": "Catalyzing Climate Finance (Shandong Green Development Fund)",
                    "GCF.family.FP098.17840": "DBSA Climate Finance Facility",
                    "GCF.family.FP151.24780": "Global Subnational Climate Fund (SnCF Global) – Technical Assistance (TA) Facility",
                    "GCF.family.FP262.26200": "Green Climate Finance Facility for Fostering Climate-Smart Agriculture in Senegal",
                    "GCF.family.FP149.16440": "Green Climate Financing Facility for Local Financial Institutions in Latin-America",
                    "UNFCCC.family.972.0": "Norwegian Climate Finance 2010",
                    "UNFCCC.family.973.0": "Norwegian Climate Finance 2011",
                    "UNFCCC.family.974.0": "Norwegian Climate Finance 2012",
                    "GEF.family.12284.0": "South-south cooperation for strengthening and establishing climate finance units",
                },
                one={
                    "GCF.family.i00000294.n0000": "Accreditation framework of the GCF",
                    "GCF.family.SAP012.21180": "Inclusive Green Financing for Climate Resilient and Low Emission Smallholder Agriculture",
                    "CIF.family.XPCRRFP03A.0": "Kyrgyz Republic Climate Resilience Financing Facility",
                    "GCF.family.FP019.13300": "Priming Financial and Land Use Planning Instruments to Reduce Emissions from Deforestations",
                    "GCF.family.FP114.16490": "Program on Affirmative Finance Action for Women in Africa (AFAWA): Financing Climate Resilient Agricultural Practices in Ghana",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="national waste management plan",
    inputs=request(
        query="national waste management plan",
        labels=[
            "country::URY",
            "region::LCN",
        ],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.11035.0": "Resolution 18/2024 approving the National Waste Management Plan",
                },
                two={
                    "CCLW.family.11034.0": "Law No. 19.829 on Integrated Waste Management",
                },
                one={
                    "CCLW.family.i00002979.n0000": "Circular Economy National Strategy",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="youngo - views from parties and non-party stakeholders on the elements for the consideration of outputs component taking into account the informal note by the co-chairs",
    inputs=request(
        "youngo - views from parties and non-party stakeholders on the elements for the consideration of outputs component taking into account the informal note by the co-chairs"
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.1795.0": "YOUNGO - Views from parties and non-party stakeholders on the elements for the consideration of outputs component taking into account the in",
                    "UNFCCC.family.1877.0": "YOUNGO GST Submission - Views from parties and non-party stakeholders on the elements for the consideration of outputs component taking into",
                },
                one={
                    "UNFCCC.family.1252.0": "Submission for the First Global Stocktake Submitted by: Nationally Determined Contributions (NDCs) Working Group, YOUNGO, Care About Climate",
                    "UNFCCC.family.1682.0": "YOUNGO GST Submission",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="plano clima",
    inputs=request("plano clima"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00009412.n0000": "Brazil's Climate Plan 2024-2035 (Plano Clima 2024-2035)",
                },
                two={
                    "CCLW.family.1094.0": "National Plan on Climate Change",
                    "CCLW.family.i00001053.n0000": "National Plan on Climate Change (PNMC)",
                    "CCLW.family.i00002515.n0000": "Resolution 3 of September 14, 2023, from the Interministerial Committee on Climate Change (CIM)",
                },
                one={
                    "UNFCCC.family.i00007012.n0000": "Brazil National Adaptation Plan. NAP2",
                    "CCLW.family.i00009428.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Agriculture and Livestock",
                    "CCLW.family.i00009479.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Industry and Mining",
                    "CCLW.family.i00009546.n0000": "Brazil's Cross-Cutting Strategy for Monitoring, Management, Evaluation, and Transparency",
                    "CCLW.family.i00009417.n0000": "Brazil's National Adaptation Strategy (Estratégia Nacional de Adaptação)",
                    "CCLW.family.i00009424.n0000": "Brazil's National Mitigation Strategy (Estratégia Nacional de Mitigação)",
                    "CCLW.family.1092.0": "Law 12.187/2009, establishing the National Policy on Climate Change (NPCC), regulated by Decree 7.390/2010",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="inflation reduction act",
    inputs=request("inflation reduction act"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10699.0": "Inflation Reduction Act",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="contracts for difference",
    inputs=request("contracts for difference"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "OEP.family.i00000174.n0000": "Consultation response: Introducing a Contract for Difference (CfD) Sustainable Industry Reward (SIR)",
                    "CCLW.family.1765.1": "Contracts for Difference",
                    "CCLW.family.1765.0": "Energy Act 2013",
                },
                two={
                    "CCLW.family.i00006826.n0000": "Act on State aid for investments in new nuclear power (2025:587)",
                    "CCLW.family.i00002510.n0000": "Clean Power 2030 Action Plan",
                    "CCLW.family.10668.0": "Decision of the Council of Ministers (DCM) no. 519 “On the approval of the Market Model of the Power Sector”",
                    "CCLW.family.10500.0": "Germany’s recovery and resilience plan (DARP)",
                    "CCLW.family.i00010629.n0000": "Greenhouse Gas Removals (GGR): Business Model",
                    "CCLW.family.10016.0": "Law on Promoting the Use of Energy from Renewable Sources(No. 10 of 26.02.2016)",
                },
                one={
                    "CCLW.family.2010.0": "Act of 20 February 2015 on renewable energy sources, last amended by Act of 9 October 2025 (RES Act)",
                    "CCLW.family.10517.0": "2030 emissions reduction plan - Canada’s Next Steps for Clean Air and a Strong Economy",
                    "CCLW.family.i00009637.n0000": "Belgium Update of the Belgian National Energy and Climate Plan 2021-2030 (NECP 2025)",
                    "CPR.family.i00007324.n0000": "Canada Growth Fund",
                    "CCLW.family.10238.0": "Carbon Budget and Growth Delivery Plan",
                    "UNFCCC.family.291.0": "Climate Change 2022: Mitigation of Climate Change",
                    "UNFCCC.family.i00000079.n0000": "Luxembourg. National Communication. NC8; Biennial Report. BR5",
                    "CPR.family.i00006723.n0000": "Prop. 1 S (2023–2024) - Investments in Carbon Capture and Storage (CCS)",
                    "OEP.family.i00000004.n0000": "Renewable Energy Auctions: A Guide to Design",
                    "CPR.family.i00007607.n0000": "Solar Roadmap",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="japan",
    inputs=request(
        query="japan",
        labels=["category::Report"],
    ),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "OEP.family.i00000111.n0000": "Offshore Wind in Japan: Policy Agenda and Prospects",
                    "OEP.family.i00000129.n0000": "Offshore Wind Power to Support Japan’s Energy Needs: Institutions, Infrastructure and Industries for Large-Scale Deployment (March 2021)",
                    "OEP.family.i00000425.n0000": "Potential Sea Areas for Offshore Wind in Japan (Second Edition)",
                    "OEP.family.i00000506.n0000": "Powering the Offshore Wind Future in Northern Japan: Opportunities and Recommendations",
                    "OEP.family.i00000526.n0000": "Unlocking Japan's Offshore Wind Potential: Strategic Pathways to Overcome Market Bottlenecks and Drive Industrial Growth",
                },
                two={
                    "OEP.family.i00000429.n0000": "Eleven Proposals for Co-Creating the Future of Offshore Wind and the Fishing Industry",
                    "OEP.family.i00000388.n0000": "EU climate dialogues (EUCDs): support to the EU’s bilateral relations with strategic partners on climate-related policies and investments: a",
                    "OEP.family.i00000500.n0000": "Financing Offshore Wind in APAC: Assessing the Cost Competitiveness of Offshore Wind",
                    "OEP.family.i00000332.n0000": "Governing offshore wind: is an ‘Asia-Pacific Model’ emerging?",
                    "OEP.family.i00000117.n0000": "Japan's Offshore Wind Power Potential: Territorial Sea and Exclusive Economic Zone (December 2023)",
                    "OEP.family.i00000418.n0000": "Offshore Wind Development and Its Local Socio-Economic Impact in Akita Prefecture: A critical analysis with local stakeholder voices",
                    "OEP.family.i00000329.n0000": "Potential Sea Areas for Offshore Wind in Japan",
                    "OEP.family.i00000120.n0000": "Proposals for the Coexistence of Offshore Wind with Local Communities and the Fishing Industry (July 2022)",
                    "OEP.family.i00000123.n0000": "Realizing a Centralized System to Accelerate Offshore Wind Development (February 2022)",
                    "OEP.family.i00000114.n0000": "Recommendations for Accelerating the Commercialization of Floating Offshore Wind Power (December 2023)",
                    "OEP.family.i00000150.n0000": "Recommendations on Accelerating the Offshore Wind Power in Japan: To Create a Fair and Transparent Competitive Environment (August 2022)",
                    "OEP.family.i00000466.n0000": "Recommendations to support skills development for Offshore Wind in Japan",
                    "OEP.family.i00000147.n0000": "Sectoral Study: Standards, technical regulation and conformity assessment in the Japanese and European offshore wind power market: current i",
                    "OEP.family.i00000126.n0000": "Socioeconomic Analysis of Offshore Wind Power Development in Japan (December 2022)",
                    "OEP.family.i00000391.n0000": "Support facility for the implementation of EU-Japan strategic partnership agreement (SPA): study on best practices in floating offshore wind",
                    "OEP.family.i00000394.n0000": "Support facility for the implementation of EU-Japan strategic partnership agreement (SPA): study on best practices in maritime spatial plann",
                },
                one={
                    "OEP.family.i00000513.n0000": "Building Offshore Wind Economies in Asia Pacific Strategic Pathways for Industrial Growth",
                    "OEP.family.i00000385.n0000": "Mission Critical: Building the Asia Pacific Wind Energy Supply Chain for a 1.5°C World",
                    "OEP.family.i00000347.n0000": "Offshore wind power in the Asia-Pacific: Expert elicitation on costs and policies",
                    "OEP.family.i00000042.n0000": "Offshore Wind Roadmap for the M&OE Sector in Singapore",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="brazil",
    inputs=request(
        query="brazil",
        labels=["category::Report"],
    ),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "OEP.family.i00000215.n0000": "Offshore Wind Development Program: Scenarios for Offshore Wind Development in Brazil",
                    "OEP.family.i00000454.n0000": "Recommendations for Capitalising on Brazil’s Offshore Wind Opportunities",
                },
                two={
                    "OEP.family.i00000439.n0000": "Capturing the Offshore Wind Opportunity: Port Assessment",
                    "OEP.family.i00000436.n0000": "Capturing the Offshore Wind Opportunity: The Critical Role of Ports and Regional Coordination in scaling Offshore Wind in Emerging Markets a",
                    "OEP.family.i00000382.n0000": "Ensuring The Social License For Wind Projects In Latin America",
                    "OEP.family.i00000530.n0000": "Mission Critical: Building the Latin America and the Caribbean Wind Energy Supply Chain for a Clean and Just Energy Transition",
                },
                one={
                    "OEP.family.i00000010.n0000": "Going Global: Expanding Offshore Wind to Emerging Markets",
                    "OEP.family.i00000442.n0000": "The Untapped Power of BRICS+: Can Offshore Wind Be Their Next Big Leap?",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="adaptation strategy",
    inputs=request("adaptation strategy"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.8705.0": "Adaptation strategy to climate change in the Czech Republic",
                    "CCLW.family.i00009417.n0000": "Brazil's National Adaptation Strategy (Estratégia Nacional de Adaptação)",
                    "CCLW.family.rtl_62.0": "Canada’s National Adaptation Strategy and Adaptation Action Plan",
                    "CPR.family.i00006823.n0000": "Climate Change Adaptation Strategy and Action Plan (CCASAP) 2024-2030",
                    "CCLW.family.i00002844.n0000": "Climate Change Adaptation Strategy for the period to 2040 with a view to 2070",
                    "CCLW.family.9771.0": "EU strategy on adaptation to climate change",
                    "CCLW.family.i00002804.n0000": "German Climate Adaptation Strategy 2024",
                    "CCLW.family.8708.0": "National Climate Adaptation Strategy (NAS)",
                    "CCLW.family.1260.0": "National Climate Change Adaptation Strategy",
                    "CCLW.family.1626.0": "National Climate Change Adaptation Strategy",
                    "CCLW.family.1074.0": "National Climate Change Adaptation Strategy",
                    "CCLW.family.8497.0": "National Climate Change Adaptation Strategy",
                    "CPR.family.i00002466.n0000": "National climate change adaptation strategy (2018)",
                    "CCLW.family.9348.0": "National Climate Change Adaptation Strategy (National Climate Change Plan)",
                    "CCLW.family.9864.0": "National Climate Change Adaptation Strategy and Action Plan",
                    "CCLW.family.2017.0": "National Climate Resilience and Adaptation Strategy",
                    "CCLW.family.2004.0": "National Strategy on Adaptation to Climate Change",
                    "CCLW.family.i00002958.n0000": "National Strategy on Adaptation to Climate Change (SNASC) for the period 2024-2030, with a perspective of 2050",
                    "CPR.family.i00002565.n0000": "The Austrian strategy for adaptation to climate change (2017)",
                    "CCLW.family.1041.0": "The Austrian Strategy for Adaptation to Climate Change (NAS)",
                    "CCLW.family.8704.0": "The National Strategy for Climate Change Adaptation",
                    "CCLW.family.1313.0": "The National Strategy for Climate Change Adaptation",
                    "CCLW.family.8802.0": "The National Strategy for Climate Change Adaptation",
                },
                two={
                    "CPR-DE-BW-2023-661da3b6f847e86f916e2e71294b847f-policy": "Baden-Württemberg Climate Change Adaptation Strategy",
                    "CPR-CA-BC-2022-8956fafe087f15da8e7d331d44426362-policy": "British Columbia Climate Preparedness and Adaptation Strategy (CPAS)",
                    "CPR-ES-CT-2023-b899adc9ab918a961b96d5cb965b6154-policy": "Catalan Climate Change Adaptation Strategy 2021–2030 (ESCACC30)",
                    "CCLW.family.i00010680.n0000": "Climate adaptation strategy for transport",
                    "CPR-ES-19574-2022-3edf934523adb290e545560f05028cda-policy": "Gran Canaria Climate Change Adaptation Strategy",
                    "CCLW.family.8733.0": "National Adaptation Strategy for the Agricultural Sector 2014-2020",
                    "CPR.family.i00002625.n0000": "National adaptation strategy to address climate change in the agriculture sector in Belize",
                    "CPR-AU-NSW-2022-8e6fc65d6a48fc546296dccdf7ffcfaf-policy": "New South Wales Climate Change Adaptation Strategy",
                    "CPR.family.i00002472.n0000": "Saint Lucia’s sectoral adaptation strategy and action plan for the agriculture sector (Agriculture SASAP) 2018-2028",
                    "CCLW.family.i00002439.n0000": "Strategy for the Adaptation of the Spanish Coastline to Climate Change",
                    "CCLW.family.i00003224.n0000": "Transport Infrastructure Ireland: Climate Adaptation Strategy",
                    "CPR-GB-WLS-2024-a2dc786ef738985e5b3cdcccf42f5d14-policy": "Wales Climate Adaptation Strategy",
                },
                one={
                    "CPR.family.i00002236.n0000": "Transport Adaptation Strategy",
                    "CCLW.family.8703.0": "Turkey's National Climate Change Adaptation Strategy and Action Plan",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="france",
    inputs=request("france"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00004433.n0000": "3rd National Climate Change Adaptation Plan (2025)",
                    "UNFCCC.family.i00000816.n0000": "France Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00006510.n0000": "France National Adaptation Plan. NAP1",
                    "CCLW.family.i00004188.n0000": "France Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.10181.0": "Law No 2021-1104 on the fight on climate change and resilience",
                    "CCLW.family.2002.0": "Law no. 2015-992 on Energy Transition for Green Growth (Energy Transition Law)",
                    "CCLW.family.9361.0": "Law no. 2019-1147 on Energy and the climate",
                    "CCLW.family.i00009034.n0000": "Multiannual Energy Programme (PPE), approved by Decree No. 76 of 12 February 2026",
                    "UNFCCC.family.1066.0": "National low carbon strategy of France (revised LT LEDS)",
                },
                two={
                    "ICCN.family.i00000072.n0000": "2026 Annual Report – Climate Hazards: France Faces Its Responsibilities",
                    "UNFCCC.family.i00007128.n0000": "France 7th National Report. NR7 (2026)",
                    "UNFCCC.family.i00001464.n0000": "France Biennial Report. BR5",
                    "CCLW.family.9502.0": "France Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "UNFCCC.family.518.0": "France National Communication. NC7",
                    "UNFCCC.family.i00007606.n0000": "France National Inventory Report (NIR). 2026",
                    "UNCDB.family.FRA.n0000": "France National Targets. GBF-NT",
                    "UNFCCC.family.513.0": "France Nationally Determined Contribution. NDC1 (Updated submission)",
                    "CCLW.family.9632.0": 'France Relaunch Plan ("France Relance")',
                    "CCLW.family.i00009031.n0000": "France's Roadmap for Transitioning Away from Fossil Fuels",
                    "CCLW.family.10499.0": "France’s recovery and resilience plan",
                    "CCLW.family.9474.0": "French Strategy for Energy and Climate",
                    "CCLW.family.9384.0": "National Low-Carbon Strategy (SNBC)",
                    "CCLW.family.10620.0": "Polar strategy of France on the horizon 2030",
                },
                one={
                    "UNFCCC.family.i00003526.n0000": "France Biennial Report. BR2",
                    "UNFCCC.family.i00003518.n0000": "France Biennial Report. BR3",
                    "UNFCCC.family.516.0": "France Biennial Report. BR4",
                    "UNFCCC.family.i00003545.n0000": "France National Communication. NC1",
                    "UNFCCC.family.i00003548.n0000": "France National Communication. NC2",
                    "UNFCCC.family.i00003542.n0000": "France National Communication. NC3",
                    "UNFCCC.family.i00003538.n0000": "France National Communication. NC4",
                    "UNFCCC.family.i00003534.n0000": "France National Communication. NC5",
                    "UNFCCC.family.i00003530.n0000": "France National Communication. NC6",
                    "UNFCCC.family.i00001932.n0000": "France National Inventory Report (NIR). 2023",
                    "UNFCCC.family.i00002503.n0000": "France National Inventory Report (NIR). 2024",
                    "UNFCCC.family.i00002210.n0000": "France National Inventory Report (NIR). 2025",
                    "UNFCCC.family.i00005331.n0000": "France National Report. NR6 (2019)",
                    "UNFCCC.family.521.0": "France's Nationally Determined Contributions",
                    "UNFCCC.family.514.0": "France. 2021 National Inventory Report (NIR)",
                    "UNFCCC.family.515.0": "France. 2022 National Inventory Report (NIR)",
                    "CCLW.family.i00004461.n0000": "Order on certificates of taking into account energy and environmental performance requirements and carrying out a feasibility study on the v",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="china",
    inputs=request("china"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10087.0": "15th Five-Year Plan",
                    "CCLW.family.10332.0": "Action Plan for Carbon Dioxide Peaking before 2030 (‘1+N’)",
                    "UNFCCC.family.i00000898.n0000": "China Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00006259.n0000": "China Nationally Determined Contribution. NDC3.0",
                    "CPR.family.i00006915.n0000": "Energy Law",
                    "CPR.family.i00007216.n0000": "Interim Regulations for the Management of Carbon Emission Trading",
                    "CCLW.family.i00003523.n0000": "Working Guidance for Carbon Dioxide Peaking and Carbon Neutrality in Full and Faithful Implementation of the New Development Philosophy",
                },
                two={
                    "GEF.family.5728.0": "Accelerating the Development and Commercialization of Fuel Cell Vehicles in China",
                    "UNFCCC.family.i00007423.n0000": "China 7th National Report. NR7 (2026)",
                    "UNFCCC.family.i00003102.n0000": "China Biennial Update Report. BUR4",
                    "GEF.family.11956.0": "China Capacity Building for Enhanced Transparency Phase II",
                    "UNFCCC.family.i00006166.n0000": "China Country Report. CR (2022)",
                    "GEF.family.11271.0": "China Green Hydrogen: from Production to Hard-to-Abate End Uses",
                    "UNFCCC.family.i00005163.n0000": "China National Biodiversity Strategy and Action Plan. NBSAP (2024)",
                    "UNCDB.family.CHN.n0000": "China National Targets. GBF-NT",
                    "UNFCCC.family.239.0": "China Nationally Determined Contribution. NDC1 (Updated submission)",
                    "UNFCCC.family.247.0": "China's submission to the global stocktake",
                    "UNFCCC.family.i00000072.n0000": "China. National Communication (NC). NC 4.",
                    "GEF.family.941.0": "Demonstration of Fuel Cell Bus Commercialization in China (Phase II-Part I)",
                    "GEF.family.2257.0": "Demonstration of Fuel Cell Bus Commercialization in China, Phase 2",
                    "GEF.family.4947.0": "Developing Market-based Energy Efficiency Program in China",
                    "GEF.family.380.0": "Development of Coalbed Methane Resources in China",
                    "GEF.family.11225.0": "Ecological and Low-Carbon Food Systems in China",
                    "GEF.family.781.0": "Enabling China to Prepare Initial National Communication to the UNFCCC",
                    "GEF.family.11652.0": "Enabling China to Prepare Its First Biennial Transparency Reports on Climate Change under UNFCCC",
                    "GEF.family.10707.0": "Enabling China to Prepare Its Fourth National Communication, and Biennial Update Reports on Climate Change",
                    "GEF.family.3100.0": "Enabling China to Prepare Its Second National Communications to UNFCCC",
                    "GEF.family.10722.0": "Facilitating Cleaner and Energy Efficient Phosphate Chemicals Industry in China (PhosChemEE) Project",
                    "GEF.family.9226.0": "Integrated Adoption of New Energy Vehicles in China",
                    "GEF.family.5360.0": "Promoting Energy Efficient Electric Motors in Chinese Industries",
                    "GEF.family.11885.0": "Transforming China’s Cooling Sector for Low-Carbon Development",
                    "GEF.family.6919.0": "Upgrading of China SHP Capacity Project",
                },
                one={
                    "UNFCCC.family.i00003107.n0000": "China Biennial Update Report. BUR1",
                    "UNFCCC.family.241.0": "China Biennial Update Report. BUR2",
                    "UNFCCC.family.i00003110.n0000": "China Biennial Update Report. BUR3",
                    "UNFCCC.family.i00003114.n0000": "China National Communication. NC1",
                    "UNFCCC.family.i00003117.n0000": "China National Communication. NC2",
                    "UNFCCC.family.243.0": "China National communication. NC3",
                    "UNFCCC.family.238.0": "China Nationally Determined Contribution. NDC1 (Archived)",
                    "UNFCCC.family.303.0": "Collective Input to the Global Stocktake Submission by the Islamic Republic of Pakistan on behalf of the Group of 77 and China",
                    "UNFCCC.family.1764.0": "G77 AND CHINA SUBMISSION ON THE ELEMENTS FOR THE CONSIDERATION OF OUTPUTS OF THE GST",
                    "UNFCCC.family.1837.0": "Views of the Group of 77 and China: Process and Substance for the Consideration of Outputs Component of the First Global Stocktake",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="maldives",
    inputs=request("maldives"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00005670.n0000": "Energy Act (18/2021)",
                    "CCLW.family.8583.0": "Climate Change Policy Framework",
                    "CCLW.family.11090.0": "Climate Emergency Act (Act no. 9/2021)",
                    "CCLW.family.i00005739.n0000": "Energy Policy and Strategy 2024–2029",
                    "UNFCCC.family.i00000716.n0000": "Maldives Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00000501.n0000": "Maldives Nationally Determined Contribution. NDC3.0",
                },
                two={
                    "GEF.family.11411.0": "A Holistic Approach to Food Systems Resilience and Adaptation in Maldives",
                    "GCF.family.FP165.20490": "Building Climate Resilient Safer Islands in the Maldives",
                    "GEF.family.10317.0": "Capacity Strengthening for Improved Transparency of Climate Change Mitigation and Adaptation Actions in the Maldives",
                    "CCLW.family.1446.0": "Environmental Protection and Preservation Act of the Maldives",
                    "GEF.family.4431.0": "Increasing Climate Change Resilience of Maldives through Adaptation in the Tourism Sector",
                    "GEF.family.10301.0": "Integrated, Sustainable and Low Emissions Transport in the Maldives",
                    "UNFCCC.family.i00001665.n0000": "Maldives Biennial Update Report. BUR1",
                    "CCLW.family.i00005751.n0000": "Maldives Disaster Risk Reduction Strategy 2024–2030",
                    "CCLW.family.i00005754.n0000": "Maldives Energy Efficiency Guideline for Buildings",
                    "UNFCCC.family.787.0": "Maldives National Communication. NC2",
                    "CCLW.family.1444.0": "Maldives National Energy Policy & Strategy",
                    "CCLW.family.i00005679.n0000": "Maldives National Framework for Management of Protected & Conserved Areas 2024-2029",
                    "CCLW.family.1445.0": "Maldives National Strategy for Sustainable Development",
                    "UNFCCC.family.786.0": "Maldives Nationally Determined Contribution. NDC1 (Updated submission)",
                    "CCLW.family.i00005673.n0000": "Maldives Tourism Climate Action Plan: Strategic Pathways for Climate Resiliency in Tourism",
                    "CPR.family.i00002517.n0000": "Maldives’ nationally determined contribution (NDC) implementation plan",
                    "GEF.family.310.0": "National GHG Inventory and Vulnerability Assessment for the Maldives : A Climate Change Enabling Activity",
                    "CCLW.family.i00005667.n0000": "National Strategic Framework to Mobilize International Climate Finance to Address Climate Change in the Maldives 2020-2024",
                    "CCLW.family.i00005748.n0000": "Paving the Way for a Just Energy Transition in Maldives: Roadmap for the Energy Sector 2024–2033",
                    "CIF.family.XSREMV025A.0": "Preparing Outer Island Sustainable Electricity Development Project / Technical Assistance: Capacity Development of the Maldives Energy Autho",
                    "GEF.family.11251.0": "Strengthening Biodiversity Conservation in Protected Areas in Maldives",
                    "GCF.family.FP007.13130": "Supporting vulnerable communities in Maldives to manage climate change-induced water shortages",
                    "CIF.family.XSRETAF03A.0": "TAF: Support to Scale Up Renewable Energy in the Maldives",
                    "CIF.family.XSREMV025B.0": "Technical Assistance: Republic of the Maldives Capacity Development of the Maldives Energy Authority",
                    "GCF.family.SAP050.23440": "Toward Risk-Aware and Climate-resilienT communities (TRACT) - Strengthening climate services and impact-based multi-hazard early warning in Maldives",
                    "CCLW.family.i00005696.n0000": "Water and Sewerage Master Plan Republic of Maldives 2021-2035",
                },
                one={
                    "UNFCCC.family.i00004323.n0000": "Maldives National Communication. NC1",
                    "UNFCCC.family.785.0": "Maldives Nationally Determined Contribution. NDC1 (Archived)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="marine",
    inputs=request(
        query="marine",
        labels=["concept::Q1282"],
    ),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.11262.0": "Accelerating PNG’s Sustainable Blue Economy through Strengthened Governance and Investment in Marine Areas.",
                    "CPR.family.i00006558.n0000": "Agreement announcing the North Pacific Marine and Regional Ecological Management Program (Acuerdo que da a conocer el Programa de Ordenamien",
                    "CPR.family.i00006555.n0000": "Agreement issuing and announcing the marine and regional part of the Marine and Regional Ecological Management Program for the Gulf of Mexic",
                    "GEF.family.3589.0": "CTI Coastal and Marine Resources Management in the Coral Triangle: Southeast Asia under Coral Triangle Initiative",
                    "CCLW.family.9762.0": "Directive 2014/89/EU establishing a framework for maritime spatial planning",
                    "GEF.family.11887.0": "Enhanced climate resilience for coastal communities and marine ecosystems: Strengthening adaptation capacities to climate change and variability through…",
                    "CCLW.family.i00003990.n0000": "Law on protection of the marine environment",
                    "CCLW.family.i00003508.n0000": "Marine Ecological Environment Protection Plan for the 14th Five-Year Period",
                    "CCLW.family.10910.0": "Marine Strategy Part One: UK updated assessment and Good Environmental Status",
                    "CCLW.family.i00001430.n0000": "Maritime Area Planning Act 2021",
                    "OEP.family.i00000236.n0000": "Maritime Spatial Planning in Europe: Discussion Paper on the Challenges and Potential Opportunities Around the Colocation of Offshore Wind E",
                    "CCLW.family.i00001798.n0000": "National Blue Economy Policy for 2024",
                    "CCLW.family.i00005820.n0000": "Norway’s integrated ocean management plans (Meld. St. 21 2023-2024)",
                    "CPR-MOZ-2024-632024-policy": "Resolution No. 63/2024 Approving The National Maritime Space Management Plan (Poem)",
                    "CCLW.family.i00008938.n0000": "Strategy for Sustainable Development of Viet Nam's Marine Economy to 2030, with a vision to 2045 (2018);",
                    "OEP.family.i00000394.n0000": "Support facility for the implementation of EU-Japan strategic partnership agreement (SPA): study on best practices in maritime spatial plann",
                    "GEF.family.10069.0": "Sustainable management of fisheries, marine living resources and their habitats in the Bay of Bengal region for the benefit of coastal states and communities",
                    "CCLW.family.i00010651.n0000": "UK Marine Policy Statement",
                },
                two={
                    "AF.family.036MBZCR.0": "Belize Marine Conservation and Climate Adaptation Initiative",
                    "GEF.family.11351.0": "Conservation and sustainable development of the Maracaibo Lake basin as a contribution to the improvement of the large marine ecosystem of t",
                    "GEF.family.11364.0": "Green, blue and healthy investments to reduce land-based pollution affecting marine ecosystems in Madagascar",
                    "GEF.family.9803.0": "Managing the Human-Biodiversity Interface in the Southern Marine Protected Areas of Haiti - MHBI",
                    "CPR-AUS-2018-7cf6c550e3e248303c4b1c6299e8a85a-law": "Marine And Coastal Act 2018",
                    "CPR.family.i00007474.n0000": "MMAF Regulation No. 1/2025 on the Procedures for Implementing Carbon Economic Value in the Marine Sector",
                    "UNFCCC.family.i00007454.n0000": "Netherlands 7th National Report. NR7 (2026)",
                    "AF.family.AF00000083.0": "Restoring marine ecosystem services by rehabilitating coral reefs to meet a changing climate future (Mauritius, Seychelles)",
                    "CCLW.family.i00002318.n0000": "Roadmap for the development of offshore wind and marine energy in Spain",
                    "CCLW.family.10258.0": "Seychelles Blue Economy Strategic Policy Framework and Roadmap",
                },
                one={
                    "UNFCCC.family.i00007387.n0000": "Costa Rica 7th National Report. NR7 (2026)",
                    "AF.family.i00000272.n0000": "Enhancing Climate Resilience of Ecosystems and Livelihoods through Adaptation Actions in the Tourism Sector in La Isabela and Estero Hondo,",
                    "UNFCCC.family.i00007119.n0000": "Equatorial Guinea 7th National Report. NR7 (2026)",
                    "GEF.family.11533.0": "Integrated management of multiple use landscapes/seascapes to promote biodiversity conservation, ecosystem restoration, improve land and mar",
                    "UNFCCC.family.i00006967.n0000": "Lebanon National Biodiversity Strategy and Action Plan. NBSAP (2025)",
                    "UNFCCC.family.i00005166.n0000": "Norway National Biodiversity Strategy and Action Plan. NBSAP (2024)",
                    "GEF.family.11116.0": "Promoting sustainable economic benefits through the conservation of critical biodiversity and ecosystem services in the Eastern Coastal Regi",
                    "UNFCCC.family.i00007264.n0000": "Sierra Leone 7th National Report. NR7 (2026)",
                    "CPR-PNG-2018-a0ae53fa2e3f2d1fa5b903f5b9298ead-policy": "The Protected Area Policy",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="offshore wind development",
    inputs=request(
        query="offshore wind development",
        labels=["category::Report"],
    ),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "OEP.family.i00000022.n0000": "Feasibility Study for Offshore Wind Farm Development in Gujarat",
                    "OEP.family.i00000025.n0000": "Feasibility Study for Offshore Wind Farm Development in Tamil Nadu",
                    "OEP.family.i00000039.n0000": "Floating Offshore Wind - A Global Opportunity",
                    "OEP.family.i00000007.n0000": "Floating Offshore Wind Development And Consenting Process - Risk and Opportunities",
                    "OEP.family.i00000156.n0000": "Floating offshore wind outlook",
                    "OEP.family.i00000379.n0000": "Global Offshore Wind Report 2024",
                    "OEP.family.i00000010.n0000": "Going Global: Expanding Offshore Wind to Emerging Markets",
                    "OEP.family.i00000001.n0000": "Guide to a Floating Offshore Wind Farm",
                    "OEP.family.i00000320.n0000": "Guide to an offshore wind farm",
                    "OEP.family.i00000135.n0000": "How Offshore Wind Development Can Support Coastal Regeneration",
                    "OEP.family.i00000281.n0000": "Industry guidance for early screening of biodiversity risk for offshore wind energy development",
                    "OEP.family.i00000412.n0000": "Making Offshore Wind Work: Key Factors for Successful Development of Offshore Wind in Emerging Markets",
                    "OEP.family.i00000168.n0000": "Offshore Wind Briefing Note: A decade to deliver the 40 GW target and the Offshore Transmission Network Review (OTNR)",
                    "OEP.family.i00000418.n0000": "Offshore Wind Development and Its Local Socio-Economic Impact in Akita Prefecture: A critical analysis with local stakeholder voices",
                    "OEP.family.i00000239.n0000": "Offshore Wind Development Program: Offshore Wind Roadmap for Romania",
                    "OEP.family.i00000197.n0000": "Offshore Wind Development Program: Roadmap for Vietnam",
                    "OEP.family.i00000215.n0000": "Offshore Wind Development Program: Scenarios for Offshore Wind Development in Brazil",
                    "OEP.family.i00000090.n0000": "Offshore Wind Energy in Australia",
                    "OEP.family.i00000111.n0000": "Offshore Wind in Japan: Policy Agenda and Prospects",
                    "OEP.family.i00000248.n0000": "Offshore Wind Roadmap for Colombia",
                    "OEP.family.i00000191.n0000": "Offshore Wind Roadmap For Sri Lanka",
                    "OEP.family.i00000141.n0000": "Offshore Wind Roadmap for the Philippines",
                    "OEP.family.i00000278.n0000": "Offshore Wind Roadmap for Turkiye",
                    "OEP.family.i00000123.n0000": "Realizing a Centralized System to Accelerate Offshore Wind Development (February 2022)",
                    "OEP.family.i00000028.n0000": "Regional Economic Impacts of Offshore Wind Development in Korea- Enhancing the role of regional industries in Honam province",
                    "OEP.family.i00000045.n0000": "Route to Market for Offshore Wind Development in Vietnam: GWEC's Statement on Implementing Vietnam's PDP 8 Target and Net Zero Commitment",
                    "OEP.family.i00000126.n0000": "Socioeconomic Analysis of Offshore Wind Power Development in Japan (December 2022)",
                    "OEP.family.i00000176.n0000": "South coast Designated Maritime Area Plan: Regional economic impact of offshore wind development",
                    "OEP.family.i00000016.n0000": "The Role of Concessional Climate Finance in Accelerating the Deployment of Offshore Wind Development in Emerging Markets",
                },
                two={
                    "OEP.family.i00000030.n0000": "Global Offshore Wind Report 2020",
                    "OEP.family.i00000036.n0000": "Global Offshore Wind Report 2021",
                    "OEP.family.i00000048.n0000": "Global Offshore Wind Report 2022",
                    "OEP.family.i00000057.n0000": "Global Offshore Wind Report 2023",
                    "OEP.family.i00000272.n0000": "Ireland’s Offshore Wind Skills Action Plan",
                    "OEP.family.i00000013.n0000": "Key Factors for Successful Development of Offshore Wind in Emerging Markets",
                    "OEP.family.i00000478.n0000": "Offshore Wind Energy and Whales",
                    "OEP.family.i00000466.n0000": "Recommendations to support skills development for Offshore Wind in Japan",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="deforestation",
    inputs=request("deforestation"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CIF.family.XFIPID019A.0": "Community-Focused Investments to Address Deforestation and Forest Degradation(CFI-ADD+)",
                    "CPR.family.i00000536.n0000": "CONPES 4021 - National Policy for the Control of Deforestation and Sustainable Management of Forests",
                    "CCLW.family.11017.0": "Decree No. 11.367/2023 creating the Permanent Interministerial Commission for the Prevention and Control of Deforestation and taking other m",
                    "CPR-EUR-2023-06944ffb8f0393580255c10680f219f4-law": "European Union Deforestation Regulation (EUDR)",
                    "CCLW.family.i00000859.n0000": "Fiji REDD-Plus Policy: Reducing emissions from deforestation and forest degradation in Fiji",
                    "GEF.family.10750.0": "Integrated Landscape Management for a zero-deforestation coffee and rice value chains in the Central South and Eastern coast of Madagascar",
                    "CCLW.family.9976.0": "Integrated Strategy for Deforestation Control and Forest Management (EICD)",
                    "UNFCCC.family.686.0": 'Joint Submission to the First Global Stocktake: A satellite-based deforestation monitoring system for tropical forests, "JICA-JAXA Forest Ea',
                    "GEF.family.12063.0": "Mexico’s first national policy for deforestation-free and low-emission: transforming the livestock sector",
                    "GEF.family.5839.0": "Mitigating Deforestation in Brazil Nut Concessions in Madre de Dios, Peru",
                    "CCLW.family.8742.0": "National Action Programme to Combat Deforestation and Land Degradation",
                    "CCLW.family.i00003569.n0000": "National Investment Plan to Reduce Deforestation and Forest Degradation (2018-2022)",
                    "CCLW.family.1703.0": "National Strategy For Reduced Emissions from Deforestation and Forest Degradation (REDD )",
                    "CCLW.family.4846.0": "National Strategy for Reducing Emissions from Deforestation and Forest Degradation",
                    "CCLW.family.i00001397.n0000": "National strategy for the reduction of Emissions from Deforestation and Forest Degradation (ENREDD+)",
                    "CPR-FRA-2018-81fbddba5a88b6787ea6b8f01945385e-policy": "National Strategy To Combat Imported Deforestation (2018-2030)",
                    "CPR-COL-1905-67b8d034cadf5dd485d93759e6721110-policy": "National Strategy To Reduce Emissions From Deforestation And Degradation Of Forests (REDD+)",
                    "CCLW.family.9737.0": "Plan to Control Illegal Deforestation and Recovery of Native Vegetation (PPCDAm and PPCerrado)",
                    "CCLW.family.i00002227.n0000": "Presidential Decree No. 06-2023 - Creation Of The National Policy To Prevent Deforestation And Forest Degradation",
                    "GCF.family.FP019.13300": "Priming Financial and Land Use Planning Instruments to Reduce Emissions from Deforestations",
                    "GCF.family.SAP015.22670": "Promoting zero-deforestation cocoa production for reducing emissions in Côte d’Ivoire (PROMIRE)",
                    "CCLW.family.rtl_52.0": "Regulation (EU) 2023/1115 on deforestation-free products (EUDR)",
                    "CCLW.family.i00007650.n0000": "Regulation 889/2012 on the criteria for determining deforestation compensation, calculation and reimbursement procedures",
                    "GCF.family.FP301.32520": "Responsible Commodities Facility - Deforestation and Conversion Free: Finance for soy production in the Cerrado, Brazil (RCF-DCF Project)",
                    "CCLW.family.i00002237.n0000": "Strategy for Reducing Emissions from Deforestation and Forest Degradation (ENDE-REDD+) 2018-2030",
                    "CCLW.family.9114.0": "Supreme Decree No. 2.914 on Deforestation monitoring and control",
                },
                two={
                    "GCF.family.SAP021.21780": "Community-based Landscape Management for Enhanced Climate Resilience and Reduction of Deforestation in Critical Watersheds",
                    "CIF.family.XNPCBR03A.0": "From the Arc of Deforestation to the Arc of Restoration in the Tocantins-Araguaia Basin",
                    "CCLW.family.i00005274.n0000": "Guatemala National REDD+ Strategy (2020-2050) (ENREDD+) [Estrategia Nacional REDD+ Guatemala (2020-2050) (ENREDD+)]",
                    "GEF.family.10599.0": "Transforming Food Systems and Reducing Deforestation in the Protected Areas and Biological Corridors landscapes from the Southern Caribbean",
                },
                one={
                    "CCLW.family.10626.0": "National Strategy for the Reduction of Deforestation and Forest Degradation (ENDDBG)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="banana",
    inputs=request("banana"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.11923.0": "Accelerating the Sustainable Transformation of Ecuadorian Banana Industry (Ecuador Green Footprint Project)",
                    "CPR-GTM-2020-72020-law": "Decree No. 7-2020 - Law For The Protection Of Plantain And Banana Cultivation In The Republic Of Guatemala",
                    "CPR-COL-2023-2303-law": "Law No. 2303 - By Which The Prevention, Mitigation, Eradication, Containment And Renewal Of Fusarium R4T Wilt Of Plantain And Banana (Musace",
                    "GEF.family.5603.0": "Reducing Vulnerability of Banana Producing Communities to Climate Change Through Banana Value Added Activities - Enhancing Food Security And",
                },
                two={
                    "GCF.family.FP182.20680": "Climate-smart initiatives for climate change adaptation and sustainability in prioritized agricultural production systems in Colombia (CSICA",
                    "CPR.family.i00002625.n0000": "National adaptation strategy to address climate change in the agriculture sector in Belize",
                    "GEF.family.10463.0": "Promoting integrated landscape management approach for conservation of the Mount Elgon ecosystem in Eastern Uganda",
                },
                one={
                    "AF.family.AF00000298.0": "Adaptation of Small-Scale Agriculture for Improved Food Security of Resilient Communities in Papua New Guinea (ASSA)",
                    "AF.family.AF00000194.0": "Adapting to Climate Change through Sustainable Integrated Watershed Governance in Indigenous People of Ammatoa Kajang Customary Area in Bulu",
                    "UNFCCC.family.i00007857.n0000": "Belize National Biodiversity Strategy and Action Plan. NBSAP (2025)",
                    "GCF.family.SAP020.21810": "Climate resilient food security for farming households across the Federated States of Micronesia (FSM)",
                    "UNFCCC.family.i00000889.n0000": "Costa Rica Biennial Transparency Report. BTR1",
                    "GCF.family.SAP062.20230": "Dominica Community Resilience Enhancement Project (DOMCREP)",
                    "UNFCCC.family.392.0": "Dominica National Communication. NC3",
                    "UNFCCC.family.i00005015.n0000": "Dominican Republic National Drought Plan. NDP (2018)",
                    "UNFCCC.family.i00001623.n0000": "Ecuador National Communication. NC4; Biennial Update Report. BUR2",
                    "GCF.family.FP304.28640": "Enhancing Sustainable Land Management and Climate-Resilient Agri-food Systems in Côte d'Ivoire (LARACI)",
                    "GCF.family.FP295.22770": "Establishing Climate Resilient, Regenerative Agricultural (CRRA) systems in Tonga, Vanuatu and Samoa",
                    "GEF.family.9178.0": "Food-IAP: Support for Sustainable Food Production and Enhancement of Food Security and Climate Resilience in Burundi's Highlands",
                    "CCLW.family.8496.0": "Growth and Social Protection Strategy (2014-2018)",
                    "CCLW.family.1082.0": "National Adaptation Strategy to Address Climate Change in the Agriculture Sector of Belize",
                    "CCLW.family.i00007541.n0000": "National Landscape Restoration Strategy for Belize 2022-2030",
                    "UNFCCC.family.1094.0": "Saint Lucia National Communication. NC3",
                    "UNFCCC.family.i00007870.n0000": "Saint Vincent and the Grenadines National Biodiversity Strategy and Action Plan. NBSAP (2026)",
                    "GEF.family.11545.0": "Strengthening climate resilience of communities in Angola through community-based adaptation action",
                    "AF.family.i00000321.n0000": "Strengthening Local Adaptation Actions for Climate Resilience in Drought-Prone Food Basket Sites of Rwanda",
                    "UNFCCC.family.i00005530.n0000": "Uganda National Report. NR6 (2019)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="green hydrogen",
    inputs=request("green hydrogen"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.11065.0": "Chile Green Hydrogen Facility Project",
                    "GEF.family.11271.0": "China Green Hydrogen: from Production to Hard-to-Abate End Uses",
                    "CIF.family.XREIBR001A.0": "Expanding Green Hydrogen in Brazil – Ceara Green Hydrogen Hub",
                    "CCLW.family.10552.0": "Green Hydrogen / Green Ammonia Policy",
                    "CPR.family.i00006675.n0000": "Green Hydrogen Action Plan 2023-2030",
                    "CPR.family.i00007425.n0000": "Green Hydrogen Certification Scheme",
                    "CPR.family.i00006645.n0000": "Green Hydrogen Commercialisation Strategy (GHCS)",
                    "CCLW.family.10038.0": "Green hydrogen roadmap",
                    "CCLW.family.i00008344.n0000": "Green Hydrogen Roadmap",
                    "CCLW.family.i00002145.n0000": "Green Hydrogen Roadmap for Ecuador",
                    "CCLW.family.i00010307.n0000": "Green Hydrogen Strategy and Roadmap for Kenya",
                    "GEF.family.10918.0": "Green Hydrogen Support in Developing Countries",
                    "CPR.family.i00006716.n0000": "Morocco Green Hydrogen Offer",
                    "CPR.family.i00007422.n0000": "National Green Hydrogen Mission",
                    "CCLW.family.i00005238.n0000": "National Green Hydrogen Strategy",
                    "CCLW.family.10130.0": "National Green Hydrogen Strategy 2020",
                    "CCLW.family.10554.0": "National Roadmap for Green Hydrogen",
                    "CCLW.family.i00006913.n0000": "National Strategy for the Development of Green Hydrogen and its Derivatives in Tunisia, 2024",
                    "CIF.family.XSRERFS12A.0": "Nepal Hydropower to Green Hydrogen Project",
                    "CIF.family.XSRETAF07A.0": "Regional: TAF: Developing policies and regulations to enable green hydrogen (GH2) investments - Bolivia, Colombia, and Peru (Latin America &",
                    "CIF.family.XPCRTAF12A.0": "Regional: TAF: Enhancing Energy Sector Contribution to the Green and Resilient Economic Recovery through Green Hydrogen - Argentina, El Sal",
                    "CIF.family.XREICO001A.0": "Support to Green Hydrogen Projects",
                    "CIF.family.XSRETAF06A.0": "TAF: Supporting Green Hydrogen Through High Technology",
                },
                two={
                    "CCLW.family.i00007995.n0000": "Agreement on the development and promotion of hydrogen and green fuels (Power-to-X strategy) (2022)",
                    "CCLW.family.10551.0": "Canada's hydrogen strategy",
                    "CCLW.family.10136.0": 'Conceptual framework "towards the green hydrogen route in Paraguay"',
                    "CPR.family.i00006720.n0000": "Hydrogen Action Plan",
                    "CPR.family.i00000049.n0000": "Hydrogen Society Roadmap",
                    "CCLW.family.i00008531.n0000": "National Hydrogen Strategy",
                    "CCLW.family.10131.0": "Resolution 40177/2020 on green hydrogen as zero emissions",
                },
                one={
                    "CCLW.family.10553.0": "2019 Hydrogen Green Paper ‘A vision for hydrogen in New Zealand’",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="nbs",
    inputs=request("nbs"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.10961.0": "Accelerating investment in nature-based solutions (NBS) to help address climate adaptation in Least Developed Countries (LDCs)",
                    "GCF.family.FP289.30570": "Building Urban Climate Resilience through Nature-based Solutions in Ethiopia",
                    "AF.family.i00000279.n0000": "Enhancing Adaptation and Resilience through Nature-based Solutions (EARNSS) in Somalia",
                    "GEF.family.11339.0": "Enhancing Nature-based Solutions and Green Infrastructure networks in urban and peri-urban areas in Chile",
                    "CCLW.family.rtl_13.0": "Federal Action Plan on Nature-Based Solutions for Climate and Biodiversity",
                    "GEF.family.11234.0": "Increasing the sustainability and resilience of agriculture/food system through nature-based solutions",
                    "GEF.family.11254.0": "Mainstreaming Nature-based Solutions in land-use systems for productive and resilient ecosystems",
                    "UNFCCC.family.1807.0": "N4C Joint Submission on Recommended Outcomes on Nature-based Solutions for the Global Stocktake",
                    "GEF.family.11960.0": "Nature for Cooling Challenge (NCC)",
                    "GEF.family.11256.0": "Nature-based Solutions for Intersectoral Nature-Positive Development in Timor-Leste",
                    "GEF.family.11677.0": "Phase 2: NBS Invest. Accelerating Investments in Nature Based Solutions to help address climate adaptation in Least Developed Countries",
                    "GEF.family.12086.0": "Resilient landscapes and Livelihoods through Integrated Landscape Management and Nature-Based Solutions in South Sudan",
                    "UNFCCC.family.1716.0": "Spatial Data Provenance Guidelines for Nature-Based Solutions (NbS) Global Stocktake Submission",
                    "GEF.family.11668.0": "Strengthening Nature-Based Solutions to Restore Ecosystems, and Conserve and Enhance Blue Carbon Stocks and Biodiversity in Viet Nam",
                    "AF.family.AF00000312.0": "Strengthening the Adaptive Capacity of Coastal Communities of Fiji to Climate Change through Nature-Based Seawalls",
                    "AF.family.AF00000281.0": "Use of Nature-based Solutions to Increase Resilience to Extreme Climate Events in the Atlantic Region of Central America (Belize, Guatemala,",
                },
                two={
                    "GEF.family.11384.0": "Catalyzing the Nature-Positive Transformation of the Agricultural Sector in Turkmenistan towards Enhanced Resilience to Climate Change project",
                    "GEF.family.11573.0": "Climate Adaptive River Basins in Sayaboury",
                    "GEF.family.11263.0": "Coastal Resilience Samoa",
                    "AF.family.i00000261.n0000": "Financing Locally Led Adaptation and Nature-based Solutions for Catchment Resilience in Southern Africa",
                    "GEF.family.11251.0": "Strengthening Biodiversity Conservation in Protected Areas in Maldives",
                },
                one={
                    "GEF.family.11253.0": "Blue and green development in food and urban sectors of Cuba",
                    "GEF.family.12087.0": "Blue-Green Atolls: Addressing Land Degradation, Groundwater Salinization & Coastal Erosion in RMI via climate resilient strategies",
                    "GEF.family.11564.0": "Building Urban Resilience to Climate Change and Transitioning to Green Economy in Somalia",
                    "GEF.family.11401.0": "Climate Resilient Transformation of Rice-based Farming and Food Systems in Central Nepal (CRAFT Nepal)",
                    "GEF.family.11351.0": "Conservation and sustainable development of the Maracaibo Lake basin as a contribution to the improvement of the large marine ecosystem of t",
                    "GEF.family.11252.0": "GEF 8: Blue Green Islands Integrated Programme for the Seychelles Child Project",
                    "GCF.family.FP151.24780": "Global Subnational Climate Fund (SnCF Global) – Technical Assistance (TA) Facility",
                    "AF.family.AF00000121.0": "Improved Resilience of Coastal Communities in Côte d’Ivoire and Ghana",
                    "GCF.family.FP092.17150": "Programme for integrated development and adaptation to climate change in the Niger Basin (PIDACC/NB)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="heatwave",
    inputs=request("heatwave"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CPR.family.i00007162.n0000": "Action plan in the health sector for heat waves and high temperatures",
                    "CPR.family.i00007150.n0000": "Heat-Action-Toolbox (2021) - A catalog of measures for protecting human health from heat",
                    "CPR.family.i00007156.n0000": "Heat-health Action Plan",
                    "CPR.family.i00007134.n0000": "Heatwave Management Plan",
                    "CCLW.family.rtl_48.0": "National Action Plan on Heat Related Illnesses",
                    "CCLW.family.rtl_49.0": "National Guidelines for Preparation of Action Plan - Prevention and Management of Heat Wave",
                    "CPR.family.i00007159.n0000": "National Heat Health Action Guidelines",
                    "CPR.family.i00007128.n0000": "National Heat Protection Plan (2024)",
                    "CPR.family.i00007131.n0000": "National Heat Strategy 2024-2030",
                    "CPR.family.i00007038.n0000": "National heatwave warning framework (2023)",
                    "CPR.family.i00007137.n0000": "National plan for preventive actions on the health effects of excessive temperatures",
                    "CPR-US-NY-2024-3c0d5eacfaaaa316c519f617db00ce28-policy": "New York State Extreme Heat Action Plan",
                    "CPR.family.i00007120.n0000": "Pakistan Heatwave Guidelines 2024",
                },
                two={
                    "GCF.family.FP305.29940": "Building the resilience of Togo's national health system and vulnerable communities to climate-sensitive health outcomes",
                    "CPR.family.i00007153.n0000": "Decision of the Minister of Aadministrative Development, Labour and Social Affairs no. (17) of 2021 on the necessary precautions to protect",
                    "CPR.family.i00007123.n0000": "Heat stress measures for outdoor work",
                    "CPR.family.i00007144.n0000": "Managing heat stress at workplace",
                },
                one={
                    "ICCN.family.i00000072.n0000": "2026 Annual Report – Climate Hazards: France Faces Its Responsibilities",
                    "CCLW.family.i00004433.n0000": "3rd National Climate Change Adaptation Plan (2025)",
                    "ICCN.family.i00000057.n0000": "A Well-Adapted UK 2026",
                    "AF.family.i00000187.n0000": "Balkan Climate Adaptation Futures: A Regional Innovation Initiative for Resilience",
                    "CCLW.family.i00009437.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Cities",
                    "CCLW.family.i00009440.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Energy",
                    "CCLW.family.i00009497.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Health",
                    "UNFCCC.family.270.0": "Climate Change 2021: The Physical Science Basis",
                    "UNFCCC.family.283.0": "Climate Change 2022: Impacts, Adaptation and Vulnerability",
                    "UNFCCC.family.i00006510.n0000": "France National Adaptation Plan. NAP1",
                    "CPR-IN-GJ-2021-d0fa89efd410a79648f9509601c1caba-policy": "Gujarat State Action Plan on Climate Change (SAPCC)",
                    "GCF.family.FP258.29450": "Multi-country Project Advancing Early Warnings for All (EW4All)",
                    "CCLW.family.i00006395.n0000": "National Disaster Management Plan (NDMP) 2025",
                    "CPR.family.i00006849.n0000": "National Health and Climate Strategy",
                    "GCF.family.SAP068.29920": "Scaling up national adaptive capacities for climate change-driven natural hazards through strengthening monitoring and early warning systems",
                    "CCLW.family.i00009839.n0000": "Sectoral Adaptation Plan - Transport",
                    "GCF.family.SAP046.21370": "Strengthening Climate Information and Multi-Hazard Early Warning Systems for Increased Resilience in Azerbaijan",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="disaster risk reduction",
    inputs=request("disaster risk reduction"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00004887.n0000": "Disaster Risk Reduction and Management Rules 2019",
                    "CCLW.family.i00004881.n0000": "Disaster Risk Reduction National Strategic Action Plan 2018-2030",
                    "CCLW.family.1177.0": "Egypt's National Strategy for Disaster Risk Reduction",
                    "CCLW.family.i00000874.n0000": "Fiji: National disaster risk reduction policy",
                    "CPR.family.i00005052.n0000": "German strategy to strengthen resilience to disasters: Implementation of the Sendai Framework for Disaster Risk Reduction (2015-2030) - Germ",
                    "CCLW.family.i00000053.n0000": "Law on Disaster Risk Reduction and Emergency Situation Management 2018",
                    "CCLW.family.i00005751.n0000": "Maldives Disaster Risk Reduction Strategy 2024–2030",
                    "CCLW.family.10704.0": "Master Plan for Disaster Risk Reduction 2017-2030",
                    "CCLW.family.1489.0": "Myanmar Action Plan for Disaster Risk Reduction",
                    "CCLW.family.i00006121.n0000": "National Action Plan to implement the National Disaster Risk Reduction Framework",
                    "CCLW.family.9027.0": "National Disaster Risk Reduction and Management Act 2016 (No. 2 of 2016)",
                    "CPR.family.i00006855.n0000": "National disaster risk reduction and management plan 2020-2030",
                    "CCLW.family.i00006033.n0000": "National Disaster Risk Reduction Framework",
                    "CCLW.family.i00004900.n0000": "National Disaster Risk Reduction Policy 2018",
                    "CPR.family.i00005080.n0000": "National disaster risk reduction strategy",
                    "CPR.family.i00006858.n0000": "National Disaster Risk Reduction Strategy (NDRRS 2023-2030)",
                    "CPR.family.i00005068.n0000": "National Disaster Risk Reduction Strategy (SN-RRC) 2019-2030",
                    "CCLW.family.i00006916.n0000": "National Disaster Risk Reduction Strategy and Action Plan to 2030 (Stratégie nationale de réduction des risques de catastrophe à l’horizon 2030 et plan…",
                    "CCLW.family.i00008896.n0000": "National Plan for Disaster Risk Reduction 2025-2029 (PNRRD)",
                    "CCLW.family.i00003787.n0000": "National Plan for Integrated Disaster Risk Reduction Management 2024-2034",
                    "CPR.family.i00006513.n0000": "National Policy for Disaster Risk Reduction",
                    "CPR.family.i00006473.n0000": "National Policy for Disaster Risk Reduction 2020-2030",
                    "CCLW.family.i00005536.n0000": "National Strategy for Disaster Risk Reduction",
                    "CCLW.family.i00004967.n0000": "National Strategy for Disaster Risk Reduction (2023-2030)",
                    "CCLW.family.i00007022.n0000": "National Strategy for Disaster Risk Reduction 2018-2030",
                    "CCLW.family.i00005324.n0000": "National Strategy for Disaster Risk Reduction 2024-2030",
                    "CCLW.family.i00003040.n0000": "National Strategy for Disaster Risk Reduction 2024-2035",
                    "UNFCCC.family.1743.0": "Political declaration of the high-level meeting on the midterm review of the Sendai Framework for Disaster Risk Reduction 2015–2030",
                    "CCLW.family.4624.0": "Strategic National Action Plan for Disaster Risk Reduction (SNAP)",
                    "CCLW.family.i00010939.n0000": "Turkey Disaster Risk Reduction Plan (TARAP) (2022-2030)",
                },
                two={
                    "CPR.family.i00006884.n0000": "Climate Change and Disaster Risk Reduction Policy 2022-2030",
                    "CPR.family.i00003040.n0000": "Disaster risk reduction national coordinating mechanisms in France (2008)",
                    "CIF.family.XPCRVC047A.0": "Disaster Vulnerability and Climate Risk Reduction",
                    "AF.family.AF00000235.0": "Implementing Measures for Climate Change Adaptation and Disaster Risk Reduction Mitigation of School Facilities in Haiti",
                    "CCLW.family.9170.0": "National Disaster Risk Reduction Strategy 2013-2018",
                    "CCLW.family.i00004012.n0000": "National Strategy for Disaster Risk Reduction 2018-2023",
                },
                one={
                    "CCLW.family.9643.0": "National Disaster Risk Reduction and Management Plan 2011-2018",
                    "CCLW.family.8239.0": "The Vanuatu Climate Change and Disaster Risk Reduction Policy 2016-2030",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="due diligence",
    inputs=request(
        query="due diligence",
        labels=["category::Law"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00001383.n0000": "Directive (EU) 2024/1760 of the European Parliament and of the Council (the 'Corporate Sustainability Due Diligence Directive' or 'CSDDD')",
                    "CPR-EUR-2023-06944ffb8f0393580255c10680f219f4-law": "European Union Deforestation Regulation (EUDR)",
                    "CCLW.family.rtl_52.0": "Regulation (EU) 2023/1115 on deforestation-free products (EUDR)",
                },
                two={
                    "CPR-SVK-2018-d73cf7b60dd465b8c977297628708b66-law": "Act On The Placing Timber And Timber Products On The Internal Market",
                    "CCLW.family.i00001361.n0000": "Commission Delegated Regulation (EU) 2023/2772 supplementing Directive 2013/34/EU as regards sustainability reporting standards",
                    "CCLW.family.11041.0": "Directive (EU) 2022/2464 amending Regulation (EU) No 537/2014 and others, as regards corporate sustainability reporting (Corporate Sustainab",
                    "CCLW.family.i00006006.n0000": "Directive 2008/98/EC on waste, amended by Directive (EU) 2018/851 and last amended by Directive (EU) 2025/1892 - (Waste Framework Directive",
                    "CCLW.family.10378.0": "Environment Act 2021",
                    "CPR-GUY-2022-c318bdec5a5bcf9ec19f2d50166a0a1d-law": "EU Forest Law Enforcement Governance And Trade (Euflegt)",
                    "CPR-VNM-2018-2c36fb3e5d182c8a0bcdc4d987c86cef-law": "Forest Law Enforcement, Governance And Trade Voluntary Partnership Agreement (VPA)",
                    "CCLW.family.i00001347.n0000": "Regulation (EU) 2023/1542 of the European Parliament and of the Council of 12 July 2023 concerning batteries and waste batteries (New Batter",
                },
                one={
                    "CCLW.family.i00008921.n0000": "Carbon Capture, Utilization and Storage Act 2025",
                    "CCLW.family.8568.0": "Commission Decision (EU) 2020/1804 establishing the EU Ecolabel criteria for electronic displays",
                    "CCLW.family.2021.0": "Consolidated Appropriations Act, 2016",
                    "CCLW.family.i00001219.n0000": "Law no.4 on the Development and Strengthening of the Financial Sector (Law 4/2023)",
                    "CCLW.family.9520.0": "Regulation (EU) 2019/2088 on sustainability‐related disclosures in the financial services sector (Sustainable Finance Disclosure Regulation",
                    "CCLW.family.10611.0": "Regulation (EU) 2021/1060 laying down common provisions on a range of support funds, amended by Regulation (EU) 2023/955",
                    "CCLW.family.10854.0": "Regulation (EU) No 575/2013 on prudential requirements for credit institutions as amended (Capital Requirements Regulation)",
                    "CCLW.family.4391.0": "Sri Lanka Sustainable Energy Authority Act",
                    "CCLW.family.1115.0": "The Canadian Environmental Protection Act 1999 (CEPA 1999) (S.C. 1999, c. 33)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="rights of nature",
    inputs=request("rights of nature"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10341.0": "Constitution of Ecuador",
                    "CCLW.family.1169.0": "National Plan for Well Living (2013-2017)",
                    "CPR-PAN-2022-2872022-law": "National Rights Of Nature Law (Ley 287 De 2022)",
                    "CPR-COL-2016-04ce9e0005cfcc1c70ba29c698eb640e-law": "Supreme Court Judgement Of The River Atrato As A Legal Subject (2017)",
                    "CPR-NZL-2017-7354b448d7ac04b5100c4a8e79d0bde5-law": "Te Awa Tupua (Whanganui River Claims Settlement) Act 2017",
                    "CCLW.family.1085.0": "The Mother Earth Law and Integral Development to Live Well, Law No 300",
                    "CPR-NZL-2025-e34cb4e25d0b6020e873b6a4513e3f2d-law": "The Taranaki Maunga Collective Redress Act 2025",
                },
                two={
                    "CCLW.family.i00002151.n0000": 'Action Plan REDD+ Ecuador "Forests for Good Living" (2016-2025)',
                    "UNFCCC.family.i00008074.n0000": "Aruba National Biodiversity Strategy and Action Plan. NBSAP (2024)",
                    "UNFCCC.family.i00007724.n0000": "Bolivia 7th National Report. NR7 (2026)",
                    "UNFCCC.family.i00000945.n0000": "Bolivia Biennial Transparency Report. BTR1",
                    "UNFCCC.family.150.0": "Bolivia National Communication. NC3",
                    "UNFCCC.family.i00004814.n0000": "Bolivia Nationally Determined Contribution. NDC3.0",
                    "CCLW.family.i00001923.n0000": "Bolivian Plurinational Policy on Climate Change (PPCC), promoting integrated development in harmony with Mother Earth",
                    "UNFCCC.family.i00000845.n0000": "Ecuador Biennial Transparency Report. BTR1; National Communication. NC5",
                    "UNFCCC.family.i00007892.n0000": "Ecuador National Biodiversity Strategy and Action Plan. NBSAP (2025)",
                    "UNFCCC.family.i00003325.n0000": "Ecuador National Communication. NC2",
                    "UNFCCC.family.403.0": "Ecuador National Communication. NC3",
                    "UNFCCC.family.i00001623.n0000": "Ecuador National Communication. NC4; Biennial Update Report. BUR2",
                    "CCLW.family.i00004945.n0000": "Homeland Plan for the Seven Transformations (2025-2031) [Plan de la Patria para las siete transformaciones (2025-2031)]",
                    "CCLW.family.1175.0": "National Strategy on Climate Change 2012-2025 (Ministerial Accord No. 095)",
                    "CCLW.family.8269.0": "Organic Code on the Environment",
                    "CCLW.family.i00002099.n0000": "Regulation to the Organic Code of the Environment",
                    "UNFCCC.family.i00006072.n0000": "Venezuela Nationally Determined Contribution. NDC3.0",
                },
                one={
                    "UNFCCC.family.i00005256.n0000": "Bolivia National Report. NR6 (2019)",
                    "CCLW.family.10715.0": 'Law for the homeland plan 2019-2025 "Tercer Plan Socialista de Desarrollo Económico y Social de la Nación de Venezuela"',
                    "UNFCCC.family.340.0": "Nationally Determined Contribution of the Plurinational State of Bolivia 2021-2030",
                    "CCLW.family.i00001872.n0000": "Supreme Decree 1696, laying down regulations on the Plurinational Authority of Mother Earth and Climate Change",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="loss & damage",
    inputs=request(
        query="loss & damage",
        labels=["concept::Q1829"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.338.0": "Constituted Body GST synthesis report: WIM ExCom Synthesis report for the technical assessment component of the first GST",
                    "UNFCCC.family.1796.0": "Loss and Damage Collaboration - Views from parties and non-party stakeholders on the elements for the consideration of outputs component tak",
                    "UNFCCC.family.1641.0": "Submission by the Climate Equity Reference Project Canada (CERP) - Can climate change fuelled loss and damage ever be fair?",
                    "UNFCCC.family.1262.0": "Submission to the First Global Stocktake The current state of play on financing loss and damage",
                    "UNFCCC.family.1437.0": "The institutional ecosystem for loss and damage - Centre for Climate and Energy Solutions C2ES",
                    "UNFCCC.family.1448.0": "The University of Cambridge on behalf of the PARIS REINFORCE project input to the first global stocktake: SYR (e) Efforts to enhance understanding, action and…",
                    "CCLW.family.i00005232.n0000": "Vanuatu Loss and Damage Policy",
                    "GEF.family.11055.0": "Vulnerable Twenty Group funding programme to leverage adaptation by averting and minimizing impacts of climate change",
                },
                two={
                    "UNFCCC.family.i00000443.n0000": "AGN Submission on the WIM",
                    "UNFCCC.family.1715.0": "iGST submission: Negotiator Briefing: A Needs-Based Approach to Loss and Damage",
                    "UNFCCC.family.i00008196.n0000": "Libya National Communication. NC1",
                    "CCLW.family.i00001246.n0000": "National Plan for Mitigation and Adaptation to Climate Change",
                    "CCLW.family.i00005054.n0000": "Resolution 153/2018 on Losses and Damages in Disasters",
                    "CCLW.family.i00004763.n0000": "Resolution No. 143/2015 on the accounting of loss and damage in the event of a disaster",
                    "UNFCCC.family.i00000431.n0000": "Review of the Warsaw International Mechanism on Loss and Damage. Submission by G77",
                    "UNFCCC.family.i00004847.n0000": "Vanuatu Nationally Determined Contribution. NDC3.0",
                },
                one={
                    "CCLW.family.i00009637.n0000": "Belgium Update of the Belgian National Energy and Climate Plan 2021-2030 (NECP 2025)",
                    "CCLW.family.10511.0": "Slovenia’s recovery and resilience plan",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="carbon trust",
    inputs=request(
        query="carbon trust",
        labels=["category::Report"],
    ),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "OEP.family.i00000482.n0000": "Challenges and opportunities for South Korean offshore wind supply chain",
                    "OEP.family.i00000469.n0000": "Designing an effective offshore wind market: Six policy pillars for success",
                    "OEP.family.i00000463.n0000": "Floating Wind Joint Industry Programme: Phase IV Summary Report",
                    "OEP.family.i00000460.n0000": "Harnessing our potential: Investment and jobs in Ireland’s offshore wind industry",
                    "OEP.family.i00000466.n0000": "Recommendations to support skills development for Offshore Wind in Japan",
                },
                two={
                    "OEP.family.i00000212.n0000": "Floating Offshore Wind Dynamic Cables: Overview of Design and Risks",
                },
                one={
                    "ICCN.family.i00000057.n0000": "A Well-Adapted UK 2026",
                    "OEP.family.i00000317.n0000": "Assessing the potential for offshore infrastructure as platforms for environmental monitoring",
                    "OEP.family.i00000284.n0000": "Atlantic Offshore Wind Transmission Study",
                    "OEP.family.i00000266.n0000": "Challenges and Opportunities of Major Maintenance for Floating Offshore Wind",
                    "OEP.family.i00000132.n0000": "Exploring Coexistence Opportunities for Offshore Wind and Fisheries in South Korea",
                    "OEP.family.i00000007.n0000": "Floating Offshore Wind Development And Consenting Process - Risk and Opportunities",
                    "OEP.family.i00000030.n0000": "Global Offshore Wind Report 2020",
                    "OEP.family.i00000135.n0000": "How Offshore Wind Development Can Support Coastal Regeneration",
                    "OEP.family.i00000093.n0000": "Independent report of the Offshore Wind Champion",
                    "OEP.family.i00000013.n0000": "Key Factors for Successful Development of Offshore Wind in Emerging Markets",
                    "OEP.family.i00000412.n0000": "Making Offshore Wind Work: Key Factors for Successful Development of Offshore Wind in Emerging Markets",
                    "OEP.family.i00000224.n0000": "Mitigating biodiversity impacts associated with solar and wind energy development",
                    "OEP.family.i00000099.n0000": "Offshore Wind Market Report: 2023 Edition",
                    "OEP.family.i00000028.n0000": "Regional Economic Impacts of Offshore Wind Development in Korea- Enhancing the role of regional industries in Honam province",
                },
            ),
        ),
    ],
)
