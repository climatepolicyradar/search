from datetime import date

from pydantic_evals import Dataset

from api.search.schemas import SearchResult
from relevance.api.models import DocumentsRequest, FieldFilter, Filter, SearchResponse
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
                "category::UN submission",
                "category::Law",
                "category::Policy",
            ),
            FieldFilter.not_contains("labels.value.type", "subdivision"),
            FieldFilter.not_contains("labels.value.id", "author_type::Non-Party"),
            FieldFilter.not_contains("labels.value.id", "un_convention::CBD"),
            FieldFilter.not_contains("labels.value.id", "author_type::UNCCD"),
            FieldFilter.not_contains("labels.value.id", "agent::UNCCD"),
            FieldFilter.not_contains("labels.value.id", "agent::Nature4Climate"),
            FieldFilter.not_contains("labels.value.id", "agent::Under2"),
            *label_filters(*labels),
        ),
        page_size=20,
        msm=MSM,
    )


dataset = Dataset[DocumentsRequest, SearchResponse[SearchResult], dict[str, str]](
    name="documents_cclw",
    cases=[],
)

dataset.add_case(
    name="Directive (EU) 2022/2464 amending Regulation (EU) No 537/2014 and others, as regards corporate sustainability reporting (Corporate Sustainability Reporting Directive or CSRD)",
    inputs=request(
        "Directive (EU) 2022/2464 amending Regulation (EU) No 537/2014 and others, as regards corporate sustainability reporting (Corporate Sustainability Reporting Directive or CSRD)"
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.11041.0": "Directive (EU) 2022/2464 amending Regulation (EU) No 537/2014 and others, as regards corporate sustainability reporting (Corporate Sustainab",
                },
                one={
                    "CCLW.family.i00001361.n0000": "Commission Delegated Regulation (EU) 2023/2772 supplementing Directive 2013/34/EU as regards sustainability reporting standards",
                    "CCLW.family.i00001383.n0000": "Directive (EU) 2024/1760 of the European Parliament and of the Council (the 'Corporate Sustainability Due Diligence Directive' or 'CSDDD')",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="obligation to provide renewable fuels 2005",
    inputs=request("obligation to provide renewable fuels 2005"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.11173.0": "Act (2005:1248) on the obligation to provide renewable fuels",
                    "CCLW.family.i00006852.n0000": "Act on the obligation to provide renewable fuels (2005:1248)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="National Climate Change Strategy 2021-2026",
    inputs=request("National Climate Change Strategy 2021-2026"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00001600.n0000": "National Climate Change Response Strategy 2021 – 2026",
                    "CCLW.family.1704.0": "National Climate Change Strategy 2021-2026",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="fca rules of tcfd",
    inputs=request("fca rules of tcfd"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.9956.0": "Financial Conduct Authority Rules to Enhance Climate-related Disclosures",
                },
                one={
                    "CCLW.family.i00001256.n0000": "Guidance on Anti-Greenwashing Rule",
                    "CPR.family.i00000455.n0000": "Mandatory Climate Information Reporting for Companies",
                    "CCLW.family.10515.0": "The Companies (Strategic Report) (Climate-related Financial Disclosure) Regulations 2022, made under the Companies Act 2006",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="power up britain",
    inputs=request("power up britain"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.11174.2": "Powering Up Britain: Overview",
                },
                two={
                    "CCLW.family.11174.1": "Energy Security Plan",
                    "CCLW.family.11174.0": "Net Zero Growth Plan",
                },
                one={
                    "CCLW.family.rtl_22.0": "2023 Green Finance Strategy",
                    "CCLW.family.9744.0": "2023 Green Finance Strategy",
                    "CCLW.family.rtl_30.0": "2030 Strategic Framework for International Climate and Nature Action",
                    "CCLW.family.10238.0": "Carbon Budget and Growth Delivery Plan",
                    "CCLW.family.rtl_37.0": "CCUS Net Zero Investment Roadmap: Capturing carbon and a global opportunity 2023",
                    "CCLW.family.rtl_35.0": "Hydrogen Investment Roadmap",
                    "CCLW.family.rtl_29.0": "International Climate Finance Strategy 2023",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="UK Climate Change Act",
    inputs=request("UK Climate Change Act"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.1755.0": "Climate Change Act 2008",
                },
                two={
                    "CCLW.family.i00001521.n0000": "The Climate Change (Targeted Greenhouse Gases) Order 2023 (S.I. 118/2023)",
                },
                one={
                    "CCLW.family.9955.0": "Carbon Accounting (Provision for 2019) Regulations 2021",
                    "CCLW.family.2066.0": "Carbon Budget Order 2016 (S.I. 785/2016)",
                    "CCLW.family.i00001518.n0000": "The Carbon Accounting (Determination of Excess UK Assigned Amount Units) Regulations 2023",
                    "CCLW.family.1755.1": "The Fifth Carbon Budget",
                    "CCLW.family.i00009676.n0000": "The Seventh Carbon Budget",
                    "CCLW.family.i00009673.n0000": "The Sixth Carbon Budget",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="climate change law uk",
    inputs=request("climate change law uk"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.1755.0": "Climate Change Act 2008",
                },
                two={
                    "CCLW.family.i00001521.n0000": "The Climate Change (Targeted Greenhouse Gases) Order 2023 (S.I. 118/2023)",
                },
                one={
                    "CCLW.family.2066.0": "Carbon Budget Order 2016 (S.I. 785/2016)",
                    "CCLW.family.i00001518.n0000": "The Carbon Accounting (Determination of Excess UK Assigned Amount Units) Regulations 2023",
                    "CCLW.family.1755.1": "The Fifth Carbon Budget",
                    "CCLW.family.i00009676.n0000": "The Seventh Carbon Budget",
                    "CCLW.family.i00009673.n0000": "The Sixth Carbon Budget",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="energy policy act us",
    inputs=request("energy policy act us"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.1776.0": "Energy Policy Act 2005 (Energy Bill)",
                },
                one={
                    "CCLW.family.9746.0": "Consolidated Appropriations Act, 2021",
                    "CCLW.family.1774.0": "Energy Independence and Security Act of 2007",
                    "CPR.family.i00007629.n0000": "Energy Policy and Conservation Act (EPCA)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="adaptation strategy",
    inputs=request("adaptation strategy"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.8705.0": "Adaptation strategy to climate change in the Czech Republic",
                    "CCLW.family.1689.0": "Adaptation to Climate Change in Switzerland: Goals, Challenges and Fields of Action (UD-1055-E) (Swiss National Adaptation Strategy: Part I)",
                    "CCLW.family.i00009417.n0000": "Brazil's National Adaptation Strategy (Estratégia Nacional de Adaptação)",
                    "CCLW.family.rtl_62.0": "Canada’s National Adaptation Strategy and Adaptation Action Plan",
                    "CCLW.family.11145.0": "Climate Change Adaptation Strategy",
                    "CPR.family.i00006823.n0000": "Climate Change Adaptation Strategy and Action Plan (CCASAP) 2024-2030",
                    "CCLW.family.i00002844.n0000": "Climate Change Adaptation Strategy for the period to 2040 with a view to 2070",
                    "CCLW.family.9771.0": "EU strategy on adaptation to climate change",
                    "CCLW.family.i00002804.n0000": "German Climate Adaptation Strategy 2024",
                    "CCLW.family.i00002886.n0000": "In View of the Climate Crisis: Iceland's Strategy on Adaptation to Climate Change",
                    "CCLW.family.8708.0": "National Climate Adaptation Strategy (NAS)",
                    "CCLW.family.1626.0": "National Climate Change Adaptation Strategy",
                    "CCLW.family.1260.0": "National Climate Change Adaptation Strategy",
                    "CCLW.family.8497.0": "National Climate Change Adaptation Strategy",
                    "CCLW.family.1074.0": "National Climate Change Adaptation Strategy",
                    "CCLW.family.9348.0": "National Climate Change Adaptation Strategy (National Climate Change Plan)",
                    "CCLW.family.9864.0": "National Climate Change Adaptation Strategy and Action Plan",
                    "CCLW.family.10422.0": "National Climate Change Adaptation Strategy, 2018",
                    "CCLW.family.2017.0": "National Climate Resilience and Adaptation Strategy",
                    "CCLW.family.2004.0": "National Strategy on Adaptation to Climate Change",
                    "CCLW.family.i00002958.n0000": "National Strategy on Adaptation to Climate Change (SNASC) for the period 2024-2030, with a perspective of 2050",
                    "CPR.family.i00002529.n0000": "Saint Kitts and Nevis: National Climate Change Adaptation Strategy",
                    "CPR.family.i00002565.n0000": "The Austrian strategy for adaptation to climate change (2017)",
                    "CCLW.family.1041.0": "The Austrian Strategy for Adaptation to Climate Change (NAS)",
                    "CCLW.family.8802.0": "The National Strategy for Climate Change Adaptation",
                    "CCLW.family.8704.0": "The National Strategy for Climate Change Adaptation",
                    "CCLW.family.1313.0": "The National Strategy for Climate Change Adaptation",
                },
                two={
                    "CCLW.family.i00010680.n0000": "Climate adaptation strategy for transport",
                    "CCLW.family.9884.0": "Decision no. 1009/2014 approving the Climate Change Adaptation Strategy by 2020",
                    "CPR.family.i00002793.n0000": "Korea's adaptation strategy to climate change",
                    "CCLW.family.8733.0": "National Adaptation Strategy for the Agricultural Sector 2014-2020",
                    "CPR.family.i00002625.n0000": "National adaptation strategy to address climate change in the agriculture sector in Belize",
                    "CCLW.family.4423.0": "National Climate Change Adaptation Strategy for Sri Lanka 2011 to 2016",
                    "CPR.family.i00002472.n0000": "Saint Lucia’s sectoral adaptation strategy and action plan for the agriculture sector (Agriculture SASAP) 2018-2028",
                    "CPR.family.i00002469.n0000": "Saint Lucia’s sectoral adaptation strategy and action plan for the fisheries sector (Fisheries SASAP) 2018-2028",
                    "CPR.family.i00002475.n0000": "Saint Lucia’s sectoral adaptation strategy and action plan for the water sector (Water SASAP) 2018-2028",
                    "CCLW.family.9415.0": "Strategy and action plan for adaptation to climate change in Luxembourg 2018-2023",
                    "CCLW.family.i00002439.n0000": "Strategy for the Adaptation of the Spanish Coastline to Climate Change",
                    "CPR.family.i00002236.n0000": "Transport Adaptation Strategy",
                    "CCLW.family.i00003224.n0000": "Transport Infrastructure Ireland: Climate Adaptation Strategy",
                    "CCLW.family.8703.0": "Turkey's National Climate Change Adaptation Strategy and Action Plan",
                },
                one={
                    "CCLW.family.1082.0": "National Adaptation Strategy to Address Climate Change in the Agriculture Sector of Belize",
                    "CPR.family.i00002466.n0000": "National climate change adaptation strategy (2018)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="Law No. 018/2022 ratifying Ordinance No. 019/PR/2021 relating to climate change",
    inputs=request(
        "Law No. 018/2022 ratifying Ordinance No. 019/PR/2021 relating to climate change"
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.11091.1": "Law No. 018/2022 ratifying Ordinance No. 019/PR/2021 relating to climate change",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="national climate plan",
    inputs=request("national climate plan"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00004145.n0000": "Austria Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00009637.n0000": "Belgium Update of the Belgian National Energy and Climate Plan 2021-2030 (NECP 2025)",
                    "CCLW.family.i00009412.n0000": "Brazil's Climate Plan 2024-2035 (Plano Clima 2024-2035)",
                    "CCLW.family.i00000200.n0000": "Climate Action Plan 2024",
                    "CCLW.family.8751.0": "Climate Action Plan 2050",
                    "CCLW.family.i00004160.n0000": "Cyprus Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004168.n0000": "Czechia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004176.n0000": "Estonia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004188.n0000": "France Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004192.n0000": "Germany Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004198.n0000": "Greece Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004209.n0000": "Ireland Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004212.n0000": "Italy Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004224.n0000": "Lithuania Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004228.n0000": "Luxembourg Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9576.0": "National Action Plan On Climate Change",
                    "CCLW.family.8282.0": "National Climate Change Plan 2050",
                    "CCLW.family.1239.0": "National Climate Plan (Plan Climat)",
                    "CCLW.family.1474.0": "National Plan Against Climate Change for 2030",
                    "CCLW.family.i00001246.n0000": "National Plan for Mitigation and Adaptation to Climate Change",
                    "CCLW.family.i00004237.n0000": "Netherlands Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004241.n0000": "Portugal Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004245.n0000": "Romania Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004249.n0000": "Slovakia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004253.n0000": "Slovenia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004259.n0000": "Spain Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.1002.0": "The National Climate Plan",
                },
                two={
                    "CCLW.family.10728.0": "ES' National Plan for Adaptation to Climate Change (NAP)",
                    "CCLW.family.9496.0": "Integrated National Energy and Climate Plan for the Republic of Croatia",
                    "CCLW.family.10234.0": "Mitigation Strategy (National Climate Change Plan)",
                    "CCLW.family.1300.0": "National Climate Change Adaptation Plan",
                    "CPR.family.i00002598.n0000": "National climate change adaptation plan",
                    "UNFCCC.family.i00007352.n0000": "National Climate Change Adaptation Plan (PNACC)",
                    "CCLW.family.i00002823.n0000": "National Climate Change Adaptation Plan 2022",
                    "CCLW.family.i00005433.n0000": "National Climate Change Mitigation Plan and Action Programmes",
                    "CCLW.family.10726.0": "National Climate Change Plan (PNCC)",
                    "CCLW.family.9418.0": "National Climate Change Plan 2015-2018",
                    "CCLW.family.8521.0": "National Climate Change Policy, Strategy and Action Plan",
                    "CCLW.family.i00001394.n0000": "National Gender and Climate Action Plan",
                    "CCLW.family.1094.0": "National Plan on Climate Change",
                    "CCLW.family.i00001053.n0000": "National Plan on Climate Change (PNMC)",
                    "CCLW.family.1078.0": "The Co-operation Agreement on the National Climate Plan and the National Climate Plan",
                },
                one={
                    "CCLW.family.9493.0": "Austria Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9494.0": "Belgium Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9498.0": "Czechia National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9502.0": "France Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9503.0": "Germany Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9506.0": "Italy Integrated National and Energy Climate Plan (NECP). 2021-2030",
                    "CCLW.family.10532.14": "National Capital Planning Commission Climate Action Plan 2021",
                    "CCLW.family.9511.0": "Netherlands Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9513.0": "Portugal National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9514.0": "Romania Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9515.0": "Slovakia Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9516.0": "Slovenia Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9517.0": "Spain Integrated National Energy and Climate Plan (NECP). 2021-2030",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="what is the croatias climate strategy",
    inputs=request("what is the croatias climate strategy"),
    metadata={"intent": "question"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00002844.n0000": "Climate Change Adaptation Strategy for the period to 2040 with a view to 2070",
                    "CCLW.family.i00005455.n0000": "Low-Carbon Development Strategy of the Republic of Croatia until 2030 with a view to 2050",
                },
                two={
                    "CCLW.family.i00004155.n0000": "Croatia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00005473.n0000": "Energy Development Strategy of the Republic of Croatia until 2030 with an outlook to 2050",
                    "CCLW.family.11143.0": "Law on Climate Change and the Protection of the Ozone Layer",
                },
                one={
                    "CCLW.family.i00005470.n0000": "Circular Spatial and Building Management Development Programme for the period 2021-2030",
                    "UNFCCC.family.358.0": "Croatia Biennial Report. BR3; National Communication. NC7",
                    "UNFCCC.family.357.0": "Croatia Biennial Report. BR4",
                    "UNFCCC.family.i00000880.n0000": "Croatia Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00000132.n0000": "Croatia National Communication. NC8; Biennial Report. BR5",
                    "CCLW.family.9496.0": "Integrated National Energy and Climate Plan for the Republic of Croatia",
                    "CCLW.family.i00005479.n0000": "Long-Term Strategy for the Renovation of the National Building Stock",
                    "CCLW.family.4787.0": "Regulation on the adoption of the Plan for the air protection, protection of the ozone layer and climate change mitigation in the Republic o",
                    "CCLW.family.i00005458.n0000": "Regulation on the establishment of the inter-sector co-ordination Commission for policy and mitigation and adaptation measures for climate c",
                    "CCLW.family.4788.0": "Strategy for Sustainable Development of the Republic of Croatia",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="necp",
    inputs=request("necp"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00004145.n0000": "Austria Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00009637.n0000": "Belgium Update of the Belgian National Energy and Climate Plan 2021-2030 (NECP 2025)",
                    "CCLW.family.i00004151.n0000": "Bulgaria Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004155.n0000": "Croatia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004160.n0000": "Cyprus Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004168.n0000": "Czechia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004172.n0000": "Denmark Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004176.n0000": "Estonia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004183.n0000": "Finland Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004188.n0000": "France Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00005918.n0000": "Georgia National Integrated Energy and Climate Plan (NECP)",
                    "CCLW.family.i00004192.n0000": "Germany Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004198.n0000": "Greece Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004202.n0000": "Hungary Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004209.n0000": "Ireland Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004212.n0000": "Italy Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004216.n0000": "Latvia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004224.n0000": "Lithuania Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004228.n0000": "Luxembourg Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004232.n0000": "Malta National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00005335.n0000": "Moldova Final National Energy and Climate Plan (NECP). 2025-2030",
                    "CCLW.family.i00009238.n0000": "National Energy and Climate Plan",
                    "CCLW.family.i00000001.n0000": "National Energy and Climate Plan",
                    "CPR.family.i00007598.n0000": "National Energy and Climate Plan of Ukraine 2025-2030",
                    "CCLW.family.i00004237.n0000": "Netherlands Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9512.0": "Poland's National Energy and Climate Plan for 2021-2030",
                    "CCLW.family.i00004241.n0000": "Portugal Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004245.n0000": "Romania Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004249.n0000": "Slovakia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004253.n0000": "Slovenia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004259.n0000": "Spain Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004263.n0000": "Sweden Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                },
                two={
                    "CCLW.family.9493.0": "Austria Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9494.0": "Belgium Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9495.0": "Bulgaria Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00001826.n0000": "Council of Ministers Resolution n.º 53/2020, last amended by Council of Ministers Resolution n.º 149/2024 approving the update of the NECP 2",
                    "CCLW.family.9497.0": "Cyprus’ Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9498.0": "Czechia National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9499.0": "Denmark Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9500.0": "Estonia National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9501.0": "Finland Integrated Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9502.0": "France Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9503.0": "Germany Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00001774.n0000": "Greece National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9505.0": "Hungary National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9496.0": "Integrated National Energy and Climate Plan for the Republic of Croatia",
                    "CCLW.family.9523.0": "Ireland National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9506.0": "Italy Integrated National and Energy Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9507.0": "Latvia National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9508.0": "Lithuania National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9509.0": "Luxembourg Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9511.0": "Netherlands Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9513.0": "Portugal National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9514.0": "Romania Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9515.0": "Slovakia Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9516.0": "Slovenia Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9517.0": "Spain Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9518.0": "Sweden Integrated National Energy and Climate Plan (NECP). 2021-2030",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="climate action plan",
    inputs=request("climate action plan"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.2043.0": "Climate Action Plan",
                    "CCLW.family.i00000553.n0000": "Climate Action Plan - all the way to net zero",
                    "CCLW.family.i00007880.n0000": "Climate Action Plan 2020",
                    "CCLW.family.i00000200.n0000": "Climate Action Plan 2024",
                    "CCLW.family.8751.0": "Climate Action Plan 2050",
                    "CCLW.family.i00005890.n0000": "Georgia's Climate Change 2024-2025 Action Plan",
                    "CCLW.family.10848.0": "Hong Kong's Climate Action Plan 2050",
                    "CCLW.family.9416.0": "Iceland’s Climate Action Plan for 2018-2030 and 2020 update",
                    "CCLW.family.9576.0": "National Action Plan On Climate Change",
                    "CCLW.family.1547.0": "National Climate Change Action Plan",
                    "CCLW.family.i00003556.n0000": "National Climate Change Action Plan (NCCAP) III 2023-2027",
                    "CCLW.family.9749.0": "Norway's climate action plan (Meld. St. 13 2020-2021)",
                    "CPR.family.i00002721.n0000": "United States of America: The President's climate action plan",
                },
                two={
                    "CCLW.family.10532.22": "Army Corps of Engineers Climate Action Plan",
                    "CPR.family.i00007327.n0000": "Aviation Climate Action Plan 2022-2030",
                    "CCLW.family.i00008559.n0000": "Canada's Aviation Climate Action Plan 2022-2030",
                    "CCLW.family.rtl_78.0": "Climate Action Plan",
                    "CCLW.family.9365.0": "Climate Action Plan",
                    "CCLW.family.rtl_79.0": "Climate Action Plan 2023",
                    "UNFCCC.family.266.0": "Climate Action Plan 2050",
                    "CCLW.family.i00004562.n0000": "Climate Action Plan for Ministry of Agriculture and Food",
                    "CCLW.family.9562.0": "Climate Action Plan of Ministry of Environment 2016-2018",
                    "CCLW.family.i00004606.n0000": "Climate Change Action Plan",
                    "CCLW.family.1392.0": "Climate Change Action Plan (CIPE Deliberation 17/2013)",
                    "CCLW.family.1720.0": "Climate Change Action Plan 2011-2023",
                    "CCLW.family.9600.0": "Climate Change Strategy and Action Plan (MCCSAP) 2016-2030",
                    "CCLW.family.10532.10": "Department of Commerce 2021 Climate Action Plan for Adaptation and Resilience",
                    "CCLW.family.10532.25": "Department of Health and Human Services 2021 Climate Action Plan",
                    "CCLW.family.10532.6": "Department of Homeland Security Climate Action Plan",
                    "CCLW.family.10532.23": "Department of Justice Climate Action Plan",
                    "CCLW.family.10532.13": "Department of Labor Climate Action Plan",
                    "CCLW.family.10532.8": "Department of the Interior Climate Action Plan 2021",
                    "CCLW.family.10532.20": "Department of the Treasury Climate Action Plan",
                    "CCLW.family.10532.4": "Department of Veteran Affairs Climate Action Plan",
                    "CCLW.family.10377.0": "Georgia’s 2030 Climate Strategy and Action Plan 2021-2023",
                    "CCLW.family.10532.17": "International Development Finance Corporation Climate Action Plan",
                    "CCLW.family.10532.7": "Millennium Challenge Corporation Climate Action Plan",
                    "CCLW.family.10532.2": "NASA Climate Action Plan",
                    "CPR.family.i00001017.n0000": "National Action Plan for Climate Change 2017-2022",
                    "CCLW.family.1699.0": "National Action Plan for Climate Change Mitigation",
                    "CCLW.family.10532.14": "National Capital Planning Commission Climate Action Plan 2021",
                    "CCLW.family.1306.0": "National Climate Change Action Plan (2008-2012; 2017-2022)",
                    "CCLW.family.8737.0": "National Climate Change Action Plan 2018-2022 (NCCAP)",
                    "CCLW.family.10532.12": "Office of Personnel Management Climate Action Plan",
                    "CCLW.family.10532.5": "Social Security Administration 2021 Climate Action Plan",
                    "CCLW.family.4266.0": "Strategy on Climate Change of the Lao PDR 2010 and Climate Change Action Plan 2013 – 2020",
                    "CCLW.family.11142.0": "US Aviation Climate Action Plan",
                },
                one={
                    "CCLW.family.i00002784.n0000": "Adaptation to climate change in Switzerland: Action Plan 2020-2025",
                    "CCLW.family.i00003089.n0000": "Cultural Heritage in a Changing Climate Action Plan for Climate Adaptation 2019–2023",
                    "CCLW.family.1160.0": "Danish strategy for adaptation to a changing climate (2008) and the Action Plan for a climate-proof Denmark (2012)",
                    "CCLW.family.i00005673.n0000": "Maldives Tourism Climate Action Plan: Strategic Pathways for Climate Resiliency in Tourism",
                    "CCLW.family.i00001394.n0000": "National Gender and Climate Action Plan",
                    "CCLW.family.i00001725.n0000": "Sector Action Plan on Environment and Climate Change",
                    "CCLW.family.i00003104.n0000": "The Swedish Marine and Water Authority's work on the action plan for climate adaptation",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="sfdr",
    inputs=request("sfdr"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.9520.0": "Regulation (EU) 2019/2088 on sustainability‐related disclosures in the financial services sector (Sustainable Finance Disclosure Regulation",
                },
                two={
                    "CCLW.family.9519.0": "Regulation (EU) 2020/852 on the establishment of a framework to facilitate sustainable investment (Taxonomy Regulation)",
                },
                one={
                    "CCLW.family.11039.0": "Regulation (EU) 2019/2089 of the European Parliament and of the Council of 27 November 2019 amending Regulation (EU) 2016/1011 as regards lo",
                    "CCLW.family.i00006296.n0000": "Strategy for Financing the Transition to a Sustainable Economy (EU Sustainable Finance Strategy)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="ira",
    inputs=request("ira"),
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
    name="uganda climate change act",
    inputs=request("uganda climate change act"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10180.0": "National Climate Change Act 2021",
                },
                two={
                    "CCLW.family.i00005355.n0000": "The National Climate Change (Climate Change Mechanisms) Regulations, 2025",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="climate change law uganda",
    inputs=request("climate change law uganda"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10180.0": "National Climate Change Act 2021",
                },
                two={
                    "CCLW.family.i00005355.n0000": "The National Climate Change (Climate Change Mechanisms) Regulations, 2025",
                },
                one={
                    "CCLW.family.9742.0": "The National Environment Act",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="ev mandate",
    inputs=request("ev mandate"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CPR.family.i00000386.n0000": "Electric Vehicle Availability Standard (regulated targets for zero-emission vehicles)",
                    "CPR.family.i00006685.n0000": "Electric Vehicle Import Mandate and ICE Vehicle Ban",
                    "CCLW.family.i00001515.n0000": "The Vehicle Emissions Trading Schemes Order (S.I. 1394/2023)",
                    "CCLW.family.i00000771.n0000": "The Vehicle Emissions Trading Schemes Order 2023",
                },
                two={
                    "CCLW.family.10849.0": "HK Roadmap on popularisation of electric vehicles",
                    "CCLW.family.10134.0": "Law 1964/2019 promoting the use of electric vehicles",
                    "CCLW.family.9696.0": "Regulation (EU) 2019/631 setting CO2 emission performance standards for new passenger cars and for new light commercial vehicles",
                },
                one={
                    "CCLW.family.i00005650.n0000": "Action Plan for the Development of Electric Vehicle Use and Charging Infrastructure",
                    "CPR.family.i00000347.n0000": "Comprehensive Roadmap for the Electric Vehicle Industry (CREVI)",
                    "CPR.family.i00007034.n0000": "Corporate Average Fuel Economy Standards for Passenger Cars and Light Trucks (CAFE)",
                    "CPR.family.i00007564.n0000": "Electric Vehicle Industry Development Act No. 11697",
                    "CCLW.family.i00004269.n0000": "Electric Vehicles White Paper (2023)",
                    "CPR.family.i00000380.n0000": "Executive Order No. 12 on Import Taxes for EVs",
                    "CCLW.family.9793.0": "Law 15/2016, of 20 October, amending Law 4/2016, of 10 March, on the promotion of electric vehicles",
                    "CCLW.family.9410.0": "Mobility orientation law 2019-1428 on transport (LOM)",
                    "CCLW.family.i00007228.n0000": "Mobility Vehicles & Technologies Roadmap",
                    "CCLW.family.9874.0": "National Electric Vehicle Policy",
                    "CCLW.family.rtl_100.0": "National Electric Vehicle Strategy",
                    "CPR.family.i00000754.n0000": "National EV Roadmap",
                    "CCLW.family.i00011016.n0000": "Parking Regulation (EVs)",
                    "CCLW.family.i00001485.n0000": "Presidential Decree on the Promotion of Electric Vehicles",
                    "CCLW.family.9193.0": "Presidential Regulation 55/2019 on electric vehicles",
                    "CCLW.family.11023.0": "Royal Decree-Law 29/2021 adopting urgent measures in the energy field to promote electric mobility, self-consumption and the deployment of renewable energies",
                    "CPR.family.i00007527.n0000": "Scheme for the Promotion of Manufacturing of Electric Passenger Cars",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="zev mandate",
    inputs=request("zev mandate"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CPR.family.i00000386.n0000": "Electric Vehicle Availability Standard (regulated targets for zero-emission vehicles)",
                    "CCLW.family.i00001515.n0000": "The Vehicle Emissions Trading Schemes Order (S.I. 1394/2023)",
                    "CCLW.family.i00000771.n0000": "The Vehicle Emissions Trading Schemes Order 2023",
                },
                two={
                    "CPR.family.i00006685.n0000": "Electric Vehicle Import Mandate and ICE Vehicle Ban",
                    "CCLW.family.9696.0": "Regulation (EU) 2019/631 setting CO2 emission performance standards for new passenger cars and for new light commercial vehicles",
                },
                one={
                    "CCLW.family.10517.0": "2030 emissions reduction plan - Canada’s Next Steps for Clean Air and a Strong Economy",
                    "CCLW.family.10905.0": "Automotive (investor) roadmap",
                    "CCLW.family.10238.0": "Carbon Budget and Growth Delivery Plan",
                    "CCLW.family.i00008303.n0000": "Charging and Hydrogen Refuelling Infrastructure Initiative",
                    "CPR.family.i00007034.n0000": "Corporate Average Fuel Economy Standards for Passenger Cars and Light Trucks (CAFE)",
                    "CCLW.family.10904.0": "Decarbonising Transport: A Better, Greener Britain",
                    "CPR.family.i00007564.n0000": "Electric Vehicle Industry Development Act No. 11697",
                    "CCLW.family.9410.0": "Mobility orientation law 2019-1428 on transport (LOM)",
                    "CPR.family.i00000123.n0000": "Safer Affordable Fuel Efficiency (SAFE) rule",
                    "CCLW.family.i00009676.n0000": "The Seventh Carbon Budget",
                    "CCLW.family.i00008213.n0000": "Zero Emission Vehicle Infrastructure Program",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="safeguard mechanism",
    inputs=request("safeguard mechanism"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00006699.n0000": "National Greenhouse and Energy Reporting (Safeguard Mechanism) Rule 2015",
                },
                two={
                    "CCLW.family.i00006091.n0000": "National Greenhouse and Energy Act 2007",
                    "CCLW.family.1038.0": "National Greenhouse and Energy Reporting Act 2007",
                    "CCLW.family.11176.0": "Safeguard Mechanism (Crediting) Amendment Act 2023",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="taxonomy",
    inputs=request("taxonomy"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00006190.n0000": "Brazilian Sustainable Taxonomy",
                    "CCLW.family.i00002424.n0000": "Colombia's Green Taxonomy",
                    "CCLW.family.i00006299.n0000": "Commission Delegated Regulation (EU) 2021/2139 supplementing Regulation (EU) 2020/852 by establishing the technical screening criteria for a",
                    "CCLW.family.i00006745.n0000": "Côte d’Ivoire Transition Taxonomy",
                    "CCLW.family.i00002427.n0000": "Georgia's Sustainable Finance Taxonomy",
                    "CCLW.family.i00003238.n0000": "Green Taxonomy",
                    "CCLW.family.i00010934.n0000": "Green Taxonomy Regulation",
                    "CCLW.family.i00002673.n0000": "Hong Kong Taxonomy for Sustainable Finance",
                    "CCLW.family.i00002668.n0000": "Indonesia's Taxonomy for Sustainable Finance",
                    "CCLW.family.i00003227.n0000": "K-Taxonomy",
                    "CCLW.family.i00002442.n0000": "Malaysia's Climate Change Principle Based Taxonomy",
                    "CCLW.family.i00002665.n0000": "Mongolia's Sustainable Development Goal Taxonomy (SDG Taxonomy)",
                    "CCLW.family.i00003270.n0000": "Philippine Sustainable Finance Taxonomy Guidelines",
                    "CCLW.family.9519.0": "Regulation (EU) 2020/852 on the establishment of a framework to facilitate sustainable investment (Taxonomy Regulation)",
                    "CCLW.family.i00000597.n0000": "Resolution N. 1587 on the approval of criteria for sustainable development projects in the Russian Federation and requirements for the verif",
                    "CCLW.family.i00003247.n0000": "Rwanda Green Taxonomy",
                    "CCLW.family.i00001439.n0000": "Singapore-Asia Taxonomy for Sustainable Finance",
                    "CCLW.family.11154.0": "South African Green Finance Taxonomy",
                    "CCLW.family.i00002679.n0000": "Sri Lanka’s Green Finance Taxonomy",
                    "CPR.family.i00007296.n0000": "Sustainable Finance Taxonomy",
                    "CCLW.family.i00003244.n0000": "Sustainable Finance Taxonomy",
                    "CCLW.family.i00003241.n0000": "Sustainable Finance Taxonomy",
                    "CPR.family.i00006576.n0000": "Sustainable Taxonomy of Mexico (Taxonomia Sostenible de México)",
                    "CCLW.family.i00003234.n0000": "Taxonomy of Green Projects",
                    "CCLW.family.i00002418.n0000": "Thailand Taxonomy Phase 1",
                },
                two={
                    "CCLW.family.i00002684.n0000": "Decision 1604/QD-NHNN Approving Vietnam’s Scheme for Green Banking Growth in Vietnam (Vietnam’s Green Taxonomy)",
                    "CCLW.family.i00001062.n0000": "Federal Decree No. 11.961/2024 on the Brazilian Sustainable Taxonomy Interinstitutional Committee",
                    "CCLW.family.i00002687.n0000": "Joint Ordinance from the Inter Institutional Committee on the Brazilian Sustainable Taxonomy no. 3, from April 26, 2024",
                    "CCLW.family.i00003267.n0000": "Principles-Based Sustainable and Responsible Investment Taxonomy for the Malaysian Capital Market (SRI Taxonomy)",
                    "CCLW.family.i00010928.n0000": "Taxonomy Framework Document",
                },
                one={
                    "CPR.family.i00006453.n0000": "Sustainable Finance Mobilization Strategy (EMFS) [Estrategia de Movilización de Financiamiento Sostenible (EMFS)]",
                    "CCLW.family.i00003261.n0000": "Sustainable Finance Policy",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="governance regulation",
    inputs=request("governance regulation"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.9492.0": "Regulation 2018/1999 on the Governance of the Energy Union and Climate Action",
                },
                two={
                    "CCLW.family.i00006367.n0000": "Commission Implementing Regulation (EU) 2020/1208 on structure, format, submission processes and review of information reported by Member St",
                },
                one={
                    "CCLW.family.i00001471.n0000": "Law on the governance of federal climate policy",
                    "CCLW.family.10112.0": "Regulation (EU) 2021/1119 establishing the framework for achieving climate neutrality, amended by Regulation (EU) 2026/667 (European Climate",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="five year plan",
    inputs=request("five year plan"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.8556.0": "11th Five-Year Plan 2011-2015",
                    "CCLW.family.10219.0": "12th Five Year Plan (2018-2023)",
                    "CCLW.family.10087.0": "15th Five-Year Plan",
                    "CCLW.family.9621.0": "5-Year and 20-Year National Development Plan",
                    "CCLW.family.i00001728.n0000": "Eighth Five Year Plan (July 2020 -June 2025)",
                    "CCLW.family.4986.0": "Five Year Indicative Development Plan (FYIDP)",
                    "CCLW.family.10703.0": "Governmental five-year program",
                    "CCLW.family.4822.0": "National Five Year Development Plan 2016/17 - 2020/21",
                    "CCLW.family.i00001412.n0000": "National Socio-Economic Development Plan (2021-2025)",
                    "CCLW.family.1356.0": "Six Five-Year National Development Plan Law and Fifth Five-Year National Development Plan - FYDP (2010-2015)",
                    "CPR.family.i00006650.n0000": "Sixteenth Five-Year Development Plan (2024/25-2028/29)",
                },
                two={
                    "CCLW.family.1314.0": "12th Five-Year Plan for the Development of National Economy and Society (2011-2015)",
                    "CCLW.family.10410.0": "14th Five Year Plan: Energy Conservation Emissions Reduction Work Plan (2021-2025)",
                    "CCLW.family.i00003368.n0000": "14th Five-Year Plan for Building Energy Efficiency and Green Building Development",
                    "CCLW.family.i00003389.n0000": "14th Five-Year Plan for Green Development of Civil Aviation",
                    "CCLW.family.i00003355.n0000": "14th Five-Year Plan for Green Industrial Development",
                    "CCLW.family.i00003502.n0000": "14th Five-Year Plan for National Comprehensive Disaster Prevention and Reduction",
                    "CCLW.family.i00003392.n0000": "14th Five-Year Plan for Railway Development",
                    "CCLW.family.i00003349.n0000": "14th Five-Year Plan for Renewable Energy Development",
                    "CPR.family.i00006776.n0000": "14th Five-Year Plan for the Construction of National Reserve Forests",
                    "CCLW.family.i00003383.n0000": "14th Five-Year Plan for the Development of a Modern Integrated Transport System",
                    "CCLW.family.i00003487.n0000": "14th Five-Year Plan for the Development of the Circular Economy",
                    "CCLW.family.10486.0": "14th Five-Year Plan: Modern Energy System Planning (2021-2025)",
                    "CCLW.family.10535.0": "14th Five-Year Plan: National Agricultural/Rural and Science and Technology Development (2021-2025)",
                    "CCLW.family.10487.0": "14th Five-Year Plan: New Energy Storage Development Implementation Plan (2021-2025)",
                    "CCLW.family.1055.0": "6th Five Year Plan (FY 2011-FY 2015)",
                    "CCLW.family.8714.0": "Eighth Five-Year National Socio-Economic Development Plan (2016-2020)",
                    "CCLW.family.1600.0": "Five Year Strategic Plan for the Environment and Natural Resources Sector (2014-2018)",
                    "CCLW.family.i00003408.n0000": "Outline of the 14th Five-Year Plan for the Protection and Development of Forestry and Grassland",
                    "CCLW.family.i00003493.n0000": "Science and Technology Innovation Plan for the Energy Sector in the 14th Five-Year Plan Period",
                    "CPR.family.i00006678.n0000": "The 14th Five-Year Plan For Protection and Development in the Forest and Grassland Sector (2021-2025)",
                    "CCLW.family.10525.0": "Wildfire Risk Five-Year Monitoring, Maintenance, and Treatment Plan",
                },
                one={
                    "CCLW.family.i00002010.n0000": "13th Energy Technology Innovation Five Year Plan (2016-2020)",
                    "CCLW.family.i00002000.n0000": "13th Ocean Energy Development Five Year Plan (2016-2020)",
                    "CCLW.family.i00001962.n0000": "13th Solar Energy Development Five Year Plan",
                    "CCLW.family.10536.1": "Socio-economic development plan for 2021-2025 (decisions No. 16/2021/QH15 and No. 32/NQ-CP)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="Regulation (EU) 2024/795",
    inputs=request("Regulation (EU) 2024/795"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10795.0": "Regulation (EU) 2021/1056 establishing the Just Transition Fund, amended by Regulation (EU) 2024/795 and Regulation (EU) 2025/1914",
                },
                two={
                    "CCLW.family.1217.0": "Directive 2003/87/EC establishing a scheme for greenhouse gas emission allowance trading - (EU Emission Trading Scheme (EU ETS))",
                    "CCLW.family.9635.2": "Regulation (EU) 2021/241 of the European Parliament and of the Council of 12 February 2021 establishing the Recovery and Resilience Facility",
                },
                one={
                    "CCLW.family.i00006291.n0000": "Horizon Europe Programme",
                    "CCLW.family.10611.0": "Regulation (EU) 2021/1060 laying down common provisions on a range of support funds, amended by Regulation (EU) 2023/955",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="Decision Introducing the Natural Resources and Environment Action Program for Implementation of the National Green Growth Strategy",
    inputs=request(
        "Decision Introducing the Natural Resources and Environment Action Program for Implementation of the National Green Growth Strategy"
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.1793.0": "National Green Growth Strategy",
                },
                one={
                    "CCLW.family.i00009028.n0000": "Action Plan of the Construction Industry on Green Growth to 2020, vision to 2030",
                    "CCLW.family.i00009022.n0000": "Green Growth Action Plan of the Industry and Trade Sector 2015-2020",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="Decision Approving the Cooperation Program for Climate Change and Green Growth in the 2016-2020 Period",
    inputs=request(
        "Decision Approving the Cooperation Program for Climate Change and Green Growth in the 2016-2020 Period"
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.1793.0": "National Green Growth Strategy",
                },
                one={
                    "CCLW.family.9702.0": "PM Decision 2044/2016 approving the Climate Change Policy Framework",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="Decree No. 58/2025/ND-CP on the development of renewable energy and new energy electricity",
    inputs=request(
        "Decree No. 58/2025/ND-CP on the development of renewable energy and new energy electricity"
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00008825.n0000": "Law No. 61/2024/QH15 on Electricity",
                },
                one={
                    "CCLW.family.i00008815.n0000": "Decree No. 57/2025/ND-CP for regulations on the purchase and sale of renewable energy",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="Long-term Energy Supply and Demand Outlook",
    inputs=request("Long-term Energy Supply and Demand Outlook"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.8646.0": "5th Strategic Energy Plan",
                },
                one={
                    "CPR.family.i00001297.n0000": "4th Strategic Energy Plan",
                    "CPR.family.i00006616.n0000": "The 7th Strategic Energy Plan",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="The Plan to Deliver Net Zero the Australian Way",
    inputs=request("The Plan to Deliver Net Zero the Australian Way"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10328.0": "Australia's long term emissions reduction plan : A whole-of-economy Plan to achieve net zero emissions by 2050",
                },
                two={
                    "UNFCCC.family.87.0": "Australia's Long-Term Low-Emission Development Strategy. LT-LEDS1",
                },
                one={
                    "UNFCCC.family.i00007759.n0000": "Australia's Long-Term Low-Emission Development Strategy. LT-LEDS3",
                    "CCLW.family.i00005560.n0000": "Net Zero Plan",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="13th Five-Year Plan for National Economic and Social Development",
    inputs=request("13th Five-Year Plan for National Economic and Social Development"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10087.0": "15th Five-Year Plan",
                },
                two={
                    "CCLW.family.1314.0": "12th Five-Year Plan for the Development of National Economy and Society (2011-2015)",
                },
                one={
                    "CCLW.family.i00002010.n0000": "13th Energy Technology Innovation Five Year Plan (2016-2020)",
                    "CCLW.family.i00001959.n0000": "13th Renewable Energy Development Five Year Plan (2016-2020)",
                    "CCLW.family.10456.0": "National Economic and Social Development Plan (2021 and 2022)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="Carbon Sinks Strategy",
    inputs=request("Carbon Sinks Strategy"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00000498.n0000": "Pathway to Net-Zero Emissions in 2050",
                },
                one={
                    "CCLW.family.8925.0": "Act on the Management and Improvement of Carbon Sink",
                    "CCLW.family.i00008623.n0000": "National Action Plan to Increase the Absorption of Greenhouse Gases by Sink Sites until 2030",
                    "CPR.family.i00000285.n0000": "Second Comprehensive Plan for Improvement of Carbon Sinks",
                    "CCLW.family.i00003324.n0000": "Third Comprehensive Plan for Improvement of Carbon Sinks (2023-2027)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="mangrove regulation",
    inputs=request("mangrove regulation"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10316.0": "Forests (Protection of Mangroves) Regulations",
                    "CCLW.family.i00007506.n0000": "National Policy on Conservation and Sustainable Utilization of Mangrove Ecosystems (2020)",
                    "CCLW.family.i00003443.n0000": "Special Action Plan for Mangrove Protection and Restoration (2020-2025)",
                },
                two={
                    "CCLW.family.i00009328.n0000": "Blue Carbon Conservation, Restoration and Accounting Program",
                    "CCLW.family.i00004837.n0000": "National Biodiversity Strategy and Action Plan 2018-2030",
                    "CCLW.family.i00007751.n0000": "National Policy on Wetlands and Marine-Coastal Spaces (2019-2029)",
                    "CCLW.family.i00004319.n0000": "Technology Needs Assessment and Technology Action Plans for Climate Change Adaptation",
                },
                one={
                    "CPR.family.i00006558.n0000": "Agreement announcing the North Pacific Marine and Regional Ecological Management Program (Acuerdo que da a conocer el Programa de Ordenamien",
                    "CCLW.family.i00007106.n0000": "Environmental Protection and Management Act",
                    "CCLW.family.9881.0": "Executive Order 193 of 2015 (Enhanced National Greening Program)",
                    "CPR.family.i00007474.n0000": "MMAF Regulation No. 1/2025 on the Procedures for Implementing Carbon Economic Value in the Marine Sector",
                    "CCLW.family.10455.0": "Resolution CONABIO 4/2007 providing for the most vulnerable ecosystems to climate change, actions and measures for their protection and asso",
                    "CCLW.family.10268.0": "Sri Lanka's Coastal Zone and Coastal Resource Management Plan (CZ&CRMP) for 2024- 2029",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="electric arc furnace",
    inputs=request("electric arc furnace"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CPR.family.i00007428.n0000": "Greening the Steel Sector in India: Roadmap and Action Plan",
                    "CCLW.family.i00003024.n0000": "Low Carbon Pathway for the Turkish Steel Sector",
                },
                two={
                    "CCLW.family.10750.0": "Action plan for a strong steel industry in Germany and Europe",
                    "CPR.family.i00001126.n0000": "National steel policy",
                },
                one={
                    "CCLW.family.11147.0": "Air Pollution Control Ordinance",
                    "UNFCCC.family.207.0": "Canada. 2021 National Inventory Report (NIR)",
                    "UNFCCC.family.i00001932.n0000": "France National Inventory Report (NIR). 2023",
                    "UNFCCC.family.i00002503.n0000": "France National Inventory Report (NIR). 2024",
                    "UNFCCC.family.i00002210.n0000": "France National Inventory Report (NIR). 2025",
                    "UNFCCC.family.514.0": "France. 2021 National Inventory Report (NIR)",
                    "UNFCCC.family.515.0": "France. 2022 National Inventory Report (NIR)",
                    "CCLW.family.9945.0": "Industrial Decarbonisation Strategy",
                    "CCLW.family.i00004249.n0000": "Slovakia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CPR.family.i00000246.n0000": "Steel Scrap Recycling Policy",
                    "CCLW.family.10333.0": "Technology Investment Roadmap",
                    "UNFCCC.family.i00000198.n0000": "United States National Inventory Report (NIR). 2024",
                    "UNFCCC.family.1535.0": "United States of America. 2021 National Inventory Report (NIR)",
                    "UNFCCC.family.1536.0": "United States of America. 2022 National Inventory Report (NIR)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="brazil nature based solutions",
    inputs=request("brazil nature based solutions"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.8776.0": "Decree No. 8.972/2017 creating the National Policy for the Recovery of Native Vegetation",
                    "CPR.family.i00006660.n0000": "PLANAVEG National Native Vegetation Recovery Plan 2025-2028",
                },
                two={
                    "UNFCCC.family.i00007012.n0000": "Brazil National Adaptation Plan. NAP2",
                    "CCLW.family.i00009434.n0000": "Brazil's Adaptation Climate Plan: Biodiversity Thematic Plan",
                    "CCLW.family.i00009437.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Cities",
                    "CCLW.family.i00009482.n0000": "Brazil's Adaptation Climate Plan: Thematic Plan for the Ocean and Coastal Zone",
                    "CCLW.family.i00009524.n0000": "Brazil's Mitigation Climate Plan: Sectoral Plan for Cities",
                    "CCLW.family.i00009509.n0000": "Brazil's Mitigation Climate Plan: Sectoral Plan for Land-Use Change in Public Areas and Collective Territories",
                    "CCLW.family.i00009417.n0000": "Brazil's National Adaptation Strategy (Estratégia Nacional de Adaptação)",
                    "CCLW.family.i00006190.n0000": "Brazilian Sustainable Taxonomy",
                    "CCLW.family.10447.0": "Law No. 12.854/2013 which encourages and incentivises actions that promote forest recovery and the implementation of agroforestry systems",
                    "CCLW.family.10460.0": "Ordinance MMA 370/2015 approving the REDD+ strategy (ENREDD+)",
                },
                one={
                    "UNFCCC.family.i00000940.n0000": "Brazil Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00001176.n0000": "Brazil National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00002936.n0000": "Brazil National Communication. NC3",
                    "CCLW.family.i00009497.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Health",
                    "CCLW.family.i00009503.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Transports",
                    "CCLW.family.i00009485.n0000": "Brazil's Adaptation Climate Plan: Thematic Plan for Traditional Peoples and Communities",
                    "CCLW.family.i00009491.n0000": "Brazil's Adaptation Climate Plan: Thematic Plan for Water Resources",
                    "CCLW.family.i00009412.n0000": "Brazil's Climate Plan 2024-2035 (Plano Clima 2024-2035)",
                    "CCLW.family.i00009543.n0000": "Brazil's Cross-cutting Strategy for Education, Training, Research, Development, and Innovation",
                    "CCLW.family.i00009534.n0000": "Brazil's Cross-cutting Strategy for Just Transition and Climate Justice",
                    "CCLW.family.i00009546.n0000": "Brazil's Cross-Cutting Strategy for Monitoring, Management, Evaluation, and Transparency",
                    "CCLW.family.i00009540.n0000": "Brazil's Cross-cutting Strategy on Means of Implementation",
                    "CPR.family.i00006657.n0000": "Ecological Transformation Plan (Plano de Transformação Ecológica, PTE)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="constitution",
    inputs=request(
        query="constitution",
        labels=["country::THA"],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10342.0": "Constitution of Thailand",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="nccrp",
    inputs=request(
        query="nccrp",
        labels=["country::ZAF"],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.1643.0": "National Climate Change Response Policy White Paper (NCCRP)",
                },
                one={
                    "CCLW.family.i00001380.n0000": "Climate Change Act, 2024",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="constitution of thailand",
    inputs=request("constitution of thailand"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10342.0": "Constitution of Thailand",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="czech republic adaptation strategy",
    inputs=request("czech republic adaptation strategy"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.8705.0": "Adaptation strategy to climate change in the Czech Republic",
                },
                two={
                    "CCLW.family.i00002791.n0000": "National Climate Change Adaptation Action Plan 2021-2025",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="czech republic adaptation",
    inputs=request("czech republic adaptation"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.8705.0": "Adaptation strategy to climate change in the Czech Republic",
                },
                two={
                    "CCLW.family.i00002791.n0000": "National Climate Change Adaptation Action Plan 2021-2025",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="czech republic adaptation strategy climate change",
    inputs=request("czech republic adaptation strategy climate change"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.8705.0": "Adaptation strategy to climate change in the Czech Republic",
                },
                two={
                    "CCLW.family.i00002791.n0000": "National Climate Change Adaptation Action Plan 2021-2025",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="argentina (Law)",
    inputs=request(
        query="argentina",
        labels=["category::Law"],
    ),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.2039.0": "Law 26.639 on Minimum Standards for Preservation of Glaciers and Periglacial Environment",
                    "CCLW.family.2008.0": "Law 27191 on Renewable Energy",
                    "CCLW.family.9402.0": "Law 27520 on Minimum Budgets for Adaptation and Mitigation to Global Climate Change",
                    "CCLW.family.10656.0": "Tax Reform Act nr. 27.430",
                },
                two={
                    "CCLW.family.8722.0": "Law 25.080 for investments in cultivated forests, amended by Law 27.487",
                    "CCLW.family.1028.0": "Law 26.123 (2006) Promotion of Hydrogen Energy",
                    "CCLW.family.2007.0": "Law 26.190 Regime for the National Promotion for the Production and Use of Renewable Sources of Electric Energy",
                    "CCLW.family.1024.0": "Law 26473 Prohibiting commercialisation of incandescent light bulbs",
                    "CPR.family.i00000917.n0000": "Law 27,487 on Extension and amendment of Law Nr 25,080 related to the investments for cultivated forests",
                    "CCLW.family.11115.0": "Law 27.424 instituting the regime to promote the distributed generation of renewable energy integrated into the public electricity network",
                    "CCLW.family.rtl_27.0": "Law 27.592 or Yolanda's Law",
                    "CCLW.family.i00004180.n0000": "Law 27.640/2001 on Regulatory Framework for Biofuels",
                    "CCLW.family.11119.0": "Law no 27.640 setting the regulatory framework for biofuels",
                    "CCLW.family.8589.0": "Law no 27424 creating the Promotion Regime for Distributed Generation of Renewable Energy Integrated in the Public Electricity Grid",
                    "CCLW.family.9017.0": "Law No. 26,509 creating the National System for the Prevention and Mitigation of Agricultural Emergencies and Disasters",
                    "CCLW.family.9015.0": "Law No. 27.287 - National System for Integral Risk Management and Civil Protection",
                    "CCLW.family.i00003898.n0000": "Law Nº 23.966/1991 - Tax on Liquid Fuels and Carbon Dioxide, amended by Decree 518/1998 and Law 27.430/2017",
                    "CPR.family.i00000197.n0000": "Resolution 267/2019 National plan for the restoration of native forests",
                    "CPR.family.i00000288.n0000": "Resolution 520/2018 on Regulation of solar thermal heaters",
                    "CCLW.family.11118.0": "Yolanda's law (no 27592)",
                },
                one={
                    "CCLW.family.1030.0": "Law 25.019 Declaring a national interest to generate electricity from wind and solar energy",
                    "CCLW.family.1027.0": "Law 26.093 (2006) Regimen of Regulation and Promotion of the Production and Sustainable Use of Biofuels",
                    "CCLW.family.11116.0": "Law no 22520 on the responsibilities of ministries",
                    "CCLW.family.9019.0": "Law No. 12,307 creating the Bicameral Commission for the attention and monitoring of natural disasters",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="kenya",
    inputs=request(
        query="kenya",
        labels=["category::Law"],
    ),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.2042.0": "Climate Change Act",
                    "CCLW.family.10149.0": "Environmental Management and Coordination (Amendment) Act (EMCA)",
                    "CPR.family.i00003065.n0000": "The Climate Change (Carbon Markets) Regulations 2024",
                },
                two={
                    "CCLW.family.i00001215.n0000": "Carbon Credit Trading and Benefit Sharing Bill",
                    "CCLW.family.i00010289.n0000": "Disaster Risk Management Act",
                    "CCLW.family.1431.0": "Energy Act 2006, Parts of which is executed by the Energy Management Regulations 2012",
                    "CCLW.family.8829.0": "Environment and Land Court Act (Cap. 12A)",
                    "CPR.family.i00001918.n0000": "Environmental Management and Coordination (Waste Management) Regulations 2006",
                    "CCLW.family.i00010301.n0000": "Health Act",
                    "CPR.family.i00006620.n0000": "Legal notice no. 47 approving the National Building Code 2024",
                    "CCLW.family.8827.0": "National Drought Management Authority Act (No. 4 of 2016)",
                    "CCLW.family.i00001201.n0000": "Physical and Land Use Planning Act",
                    "CPR.family.i00000520.n0000": "Sustainable Waste Management Act",
                    "CCLW.family.i00010262.n0000": "Water Act 2016",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="mexico",
    inputs=request(
        query="mexico",
        labels=["category::Law"],
    ),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00004933.n0000": "Energy Planning and Transition Law (Ley de Planeación y Transición Energética)",
                    "CCLW.family.1449.0": "General Law on Climate Change",
                    "CPR.family.i00006408.n0000": "General Law on Ecological Balance and Environmental Protection (LGEEPA) [Ley General de Equilibrio Ecológico y Protección al Ambiente (LGEEP",
                    "CCLW.family.8739.0": "Law of General Ecological Balance and Protection of the Environment",
                },
                two={
                    "CCLW.family.1453.0": "Accelerated Depreciation for Investments with Environmental Benefits",
                    "CPR.family.i00006570.n0000": "Biofuels Law (Ley de Biocombustibles)",
                    "CPR.family.i00006387.n0000": "Electricity Sector Law (Ley del Sector Eléctrico)",
                    "CCLW.family.1447.0": "Energy Reform Package",
                    "CCLW.family.8713.0": "General Law for Sustainable Forest Development",
                    "CPR.family.i00006396.n0000": "General Law on Mobility and Road Safety (Ley General de Movilidad y Seguridad Vial)",
                    "CPR.family.i00002048.n0000": "Law for Sustainable Rural Development",
                    "CCLW.family.i00004936.n0000": "Law of the State Public Enterprise, Federal Electricity Commission (Ley de la Empresa Pública del Estado, Comisión Federal de Electricidad)",
                    "CPR.family.i00006390.n0000": "Law of the State Public Enterprise, Petróleos Mexicanos (Ley de la Empresa Pública del Estado, Petróleos Mexicanos)",
                    "CCLW.family.1455.0": "Special Tax Law on Production and Services (carbon tax and credits)",
                    "CPR.family.i00006393.n0000": "Special Tax Law on Production and Services (Ley del Impuesto Especial sobre Producción y Servicios)",
                    "CPR.family.i00006402.n0000": "Sustainable Rural Development Law (LDRS) [Ley de Desarrollo Rural Sustentable (LDRS)]",
                },
                one={
                    "CPR.family.i00006414.n0000": "Federal Budget and Fiscal Responsibility Law (Ley Federal de Presupuesto y Responsabilidad Hacendaria)",
                    "CPR.family.i00006411.n0000": "General Law on Humanities, Sciences, Technologies and Innovation (LGHCTI) [Ley General en materia de Humanidades, Ciencias, Tecnologías e In",
                    "CPR.family.i00001764.n0000": "Law for the Use of Renewable Energies and Financing the Energy Transition (LAERFTE)",
                    "CPR.family.i00001334.n0000": "Law on the Electricity Industry",
                    "CCLW.family.8620.0": "Organic Law of the Federal Public Administration",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="bangladesh",
    inputs=request(
        query="bangladesh",
        labels=["category::Law"],
    ),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.1054.0": "Disaster Management Act",
                    "CCLW.family.1057.0": "The Climate Change Trust Act",
                },
                two={
                    "CCLW.family.1053.0": "Sustainable and Renewable Energy Development Authority Act",
                    "CCLW.family.1059.0": "The Bangladesh Energy Regulatory Commission (BERC) Act 2003",
                    "CCLW.family.i00001731.n0000": "Weather Act, 2018 (No. 28 of 2018 Law)",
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
                    "UNFCCC.family.i00006259.n0000": "China Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.245.0": "China's Mid-Century Long-Term Low Greenhouse Gas Emission Development Strategy",
                    "CCLW.family.i00008588.n0000": "Ecological and Environmental Code",
                    "CPR.family.i00006915.n0000": "Energy Law",
                    "CCLW.family.i00003523.n0000": "Working Guidance for Carbon Dioxide Peaking and Carbon Neutrality in Full and Faithful Implementation of the New Development Philosophy",
                },
                two={
                    "CCLW.family.i00003480.n0000": "Interim Regulations on the Management of Carbon Emissions Trading",
                    "UNFCCC.family.i00000898.n0000": "China Biennial Transparency Report. BTR1",
                    "UNFCCC.family.239.0": "China Nationally Determined Contribution. NDC1 (Updated submission)",
                    "CCLW.family.i00002421.n0000": "China's Green Bond Endorsed Projects Catalogue (2021 Edition)",
                    "UNFCCC.family.1844.0": "China's proposal on the methodology for reviewing the results of the first global inventory.",
                    "UNFCCC.family.1845.0": "China's Submission on the Approach to the ConsiderationofOutputs Component of the First Global Stocktake",
                    "UNFCCC.family.247.0": "China's submission to the global stocktake",
                    "UNFCCC.family.i00000072.n0000": "China. National Communication (NC). NC 4.",
                    "UNFCCC.family.1776.0": "China’s Submission on the Elements for the Considerationof Outputs Component of Global Stocktake",
                    "CCLW.family.8675.0": "Forest Law of the People's Republic of China",
                    "CPR.family.i00001885.n0000": "Grain for Green Program",
                    "CPR.family.i00006912.n0000": "Plan for Expanding Biofuel Ethanol Production and Promoting Ethanol Usage in Motor Vehicles",
                    "CCLW.family.1315.0": "Renewable Energy Law of the People's Republic of China",
                    "CCLW.family.10375.0": "Report (White paper) on China's Policies and Actions to Address Climate Change",
                    "CCLW.family.1313.0": "The National Strategy for Climate Change Adaptation",
                    "CCLW.family.10479.0": "Wetlands Conservation Law of the People's Republic of China",
                },
                one={
                    "UNFCCC.family.i00003107.n0000": "China Biennial Update Report. BUR1",
                    "UNFCCC.family.241.0": "China Biennial Update Report. BUR2",
                    "UNFCCC.family.i00003110.n0000": "China Biennial Update Report. BUR3",
                    "UNFCCC.family.i00003102.n0000": "China Biennial Update Report. BUR4",
                    "UNFCCC.family.i00003114.n0000": "China National Communication. NC1",
                    "UNFCCC.family.i00003117.n0000": "China National Communication. NC2",
                    "UNFCCC.family.243.0": "China National communication. NC3",
                    "UNFCCC.family.238.0": "China Nationally Determined Contribution. NDC1 (Archived)",
                    "UNFCCC.family.303.0": "Collective Input to the Global Stocktake Submission by the Islamic Republic of Pakistan on behalf of the Group of 77 and China",
                    "CPR.family.i00001566.n0000": "Diesel and Gasoline Sulfur Standards",
                    "CPR.family.i00001833.n0000": "Medium and Long Term Development Plan for Renewable Energy",
                    "CPR.family.i00001836.n0000": "National Climate Change Programme 2007",
                    "UNFCCC.family.1837.0": "Views of the Group of 77 and China: Process and Substance for the Consideration of Outputs Component of the First Global Stocktake",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="india",
    inputs=request("india"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.1327.0": "Energy Conservation Act",
                    "UNFCCC.family.i00007657.n0000": "India Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.632.0": "India's Long-Term Low-Emission Development Strategy. LT-LEDS1",
                    "CCLW.family.9576.0": "National Action Plan On Climate Change",
                },
                two={
                    "CPR.family.i00000178.n0000": "Energy Storage System Roadmap 2019-2032",
                    "CCLW.family.11053.0": "Faster Adoption and Manufacturing of (Hybrid &) Electric Vehicles in India (FAME)",
                    "CCLW.family.1318.1": "Finance Bill 2010",
                    "CPR.family.i00007428.n0000": "Greening the Steel Sector in India: Roadmap and Action Plan",
                    "UNFCCC.family.1786.0": "India - Submission on Consideration of Outputs of the First Global Stocktake",
                    "UNFCCC.family.i00007690.n0000": "India Biennial Transparency Report. BTR1",
                    "CCLW.family.11064.0": "India Cooling Action Plan",
                    "UNFCCC.family.i00000085.n0000": "India National Communication NC3 and Adaptation Communication. AC1",
                    "UNFCCC.family.i00003819.n0000": "India National Communication. NC3",
                    "UNFCCC.family.i00007696.n0000": "India National Inventory Report (NIR). 2024",
                    "UNFCCC.family.625.0": "India Nationally Determined Contribution. NDC1 (Updated)",
                    "CCLW.family.11062.0": "India's National Disaster Management Plan",
                    "CCLW.family.1322.0": "Integrated Energy Policy",
                    "CPR.family.i00007454.n0000": "Maritime India Vision 2030",
                    "CCLW.family.1317.0": "National Electricity Plan",
                    "CCLW.family.11052.0": "National Mission on Sustainable Habitat",
                    "CCLW.family.11054.0": "National REDD+ Strategy INDIA",
                    "CPR.family.i00001126.n0000": "National steel policy",
                    "CCLW.family.10846.0": "Securities and Exchange Board of India (Listing Obligations and Disclosure Requirements) Regulations",
                    "CCLW.family.1323.0": "Tariff Policy 2006",
                },
                one={
                    "UNFCCC.family.1.0": '"Matters Relating to the Global Stocktake referred to in Article 14 of the Paris Agreement": Submission by India – On behalf of the LMDC Group',
                    "UNFCCC.family.i00003831.n0000": "India Biennial Update Report. BUR1",
                    "UNFCCC.family.i00003823.n0000": "India Biennial Update Report. BUR2",
                    "UNFCCC.family.629.0": "India Biennial Update Report. BUR3",
                    "UNFCCC.family.i00001642.n0000": "India Biennial Update Report. BUR4",
                    "UNFCCC.family.i00003827.n0000": "India National Communication. NC1",
                    "UNFCCC.family.630.0": "India National Communication. NC2",
                    "UNFCCC.family.624.0": "India Nationally Determined Contribution. NDC1",
                    "CPR.family.i00002739.n0000": "India's human resource plan for disaster management capacity building",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="indonesia",
    inputs=request("indonesia"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.i00006643.n0000": "Indonesia National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00006067.n0000": "Indonesia Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.763.0": "Long-Term Strategy for Low Carbon and Climate Resilience 2050 (Indonesia LTS-LCCR 2050)",
                    "CCLW.family.i00010116.n0000": "Operational Plan for Indonesia's FOLU Net Sink 2030",
                    "CCLW.family.10876.0": "Presidential Regulation No. 110 of 2025 on Implementation of Carbon Economic Value Instruments and National Greenhouse Gas Emission Control",
                },
                two={
                    "CPR.family.i00006613.n0000": "Accelerating Coal Transition (ACT): Indonesia Country Investment Plan",
                    "CCLW.family.11103.0": "Blue Economy Development Framework for Indonesia’s Economic Transformation",
                    "UNFCCC.family.1785.0": "Indonesia - Views on Elements for the Consideration of Outputs of the Global Stocktake",
                    "UNFCCC.family.638.0": "Indonesia Adaptation communication. AC1",
                    "UNFCCC.family.i00000774.n0000": "Indonesia Biennial Transparency Report. BTR1",
                    "UNFCCC.family.637.0": "Indonesia National Communication. NC3",
                    "UNFCCC.family.i00003844.n0000": "Indonesia National Inventory Report (NIR). 2024",
                    "UNFCCC.family.417.0": "Indonesia Nationally Determined Contribution. NDC2.0",
                    "CCLW.family.i00010086.n0000": "Indonesia REDD+ National Strategy 2021-2030",
                    "CCLW.family.i00002668.n0000": "Indonesia's Taxonomy for Sustainable Finance",
                    "CCLW.family.11108.0": "Indonesian Ocean Policy",
                    "CCLW.family.11104.0": "Indonesian Sustainable Consumption and Production Strategy Framework for 2020-2030",
                    "CPR.family.i00007467.n0000": "National Medium-Term Development Plan (RPJMN) 2025-2029",
                    "CCLW.family.i00001222.n0000": "OJK Regulation No.14 on Carbon Trading (OJK 14/2023)",
                    "CCLW.family.11113.0": "Regulation 44/2020 on the Indonesian Sustainable Palm Oil Certification System",
                    "CPR.family.i00000025.n0000": "Roadmap for an Energy Efficient, Low-Carbon Buildings and Construction Sector in Indonesia",
                    "UNFCCC.family.1241.0": "Submission by the Government of the Republic of Indonesia to the global stocktake",
                    "CCLW.family.10237.0": "VISI Indonesia 2045",
                },
                one={
                    "UNFCCC.family.i00003840.n0000": "Indonesia Biennial Update Report. BUR1",
                    "UNFCCC.family.635.0": "Indonesia Biennial Update Report. BUR2",
                    "UNFCCC.family.636.0": "Indonesia Biennial Update Report. BUR3",
                    "CPR.family.i00001668.n0000": "Indonesia Climate Change Sectoral Roadmap - ICCSR 2009",
                    "UNFCCC.family.i00003834.n0000": "Indonesia National Communication. NC1",
                    "UNFCCC.family.i00003837.n0000": "Indonesia National Communication. NC2",
                    "UNFCCC.family.633.0": "Indonesia Nationally Determined Contribution. NDC1 (Archived)",
                    "UNFCCC.family.634.0": "Indonesia Nationally Determined Contribution. NDC1 (Updated submission)",
                    "CCLW.family.10878.0": "Indonesia's REDD+ National Strategy",
                    "CCLW.family.1328.0": "National Medium Term Development Plan 2020-2024 (RPJMN 2020-2024)",
                    "CCLW.family.9999.0": "Strategic Plan Sustainable Tourism and Green Jobs for Indonesia",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="brazil",
    inputs=request("brazil"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.i00007012.n0000": "Brazil National Adaptation Plan. NAP2",
                    "UNFCCC.family.i00000393.n0000": "Brazil Nationally Determined Contribution. NDC3.0",
                    "CCLW.family.i00009412.n0000": "Brazil's Climate Plan 2024-2035 (Plano Clima 2024-2035)",
                    "CCLW.family.i00009417.n0000": "Brazil's National Adaptation Strategy (Estratégia Nacional de Adaptação)",
                    "CCLW.family.i00009424.n0000": "Brazil's National Mitigation Strategy (Estratégia Nacional de Mitigação)",
                    "CCLW.family.i00003258.n0000": "Federal Law 15.042/2024 on the Brazilian Greenhouse Gas Emissions Trading System (SBCE)",
                    "CCLW.family.1092.0": "Law 12.187/2009, establishing the National Policy on Climate Change (NPCC), regulated by Decree 7.390/2010",
                },
                two={
                    "CCLW.family.i00001092.n0000": "Action Plan to Reduce CO2 Emissions from Brazilian Civil Aviation",
                    "UNFCCC.family.i00000940.n0000": "Brazil Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00001176.n0000": "Brazil National Adaptation Plan. NAP1",
                    "UNFCCC.family.166.0": "Brazil National Communication. NC4",
                    "UNFCCC.family.i00002036.n0000": "Brazil National Inventory Report (NIR). 2024",
                    "UNFCCC.family.i00000009.n0000": "Brazil Nationally Determined Contribution. NDC1 (2023 Adjustment)",
                    "CCLW.family.i00009434.n0000": "Brazil's Adaptation Climate Plan: Biodiversity Thematic Plan",
                    "CCLW.family.i00009437.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Cities",
                    "CCLW.family.i00009440.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Energy",
                    "CCLW.family.i00009506.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Tourism",
                    "CCLW.family.i00009546.n0000": "Brazil's Cross-Cutting Strategy for Monitoring, Management, Evaluation, and Transparency",
                    "CCLW.family.i00009540.n0000": "Brazil's Cross-cutting Strategy on Means of Implementation",
                    "CCLW.family.i00009537.n0000": "Brazil's Cross-cutting Strategy on Women and Climate",
                    "CCLW.family.i00009518.n0000": "Brazil's Mitigation Climate Plan: Sectoral Plan for Energy",
                    "CCLW.family.i00006190.n0000": "Brazilian Sustainable Taxonomy",
                    "CPR.family.i00006657.n0000": "Ecological Transformation Plan (Plano de Transformação Ecológica, PTE)",
                    "CCLW.family.i00002518.n0000": "Federal Law 14.904/2024 on guidelines for Climate Change Adaptation Plans",
                    "CPR.family.i00006764.n0000": "New Industry Brazil (Nova Indústria Brasil) 2024-2026",
                },
                one={
                    "UNFCCC.family.i00002933.n0000": "Brazil Biennial Update Report. BUR1",
                    "UNFCCC.family.i00002930.n0000": "Brazil Biennial Update Report. BUR2",
                    "UNFCCC.family.i00002925.n0000": "Brazil Biennial Update Report. BUR3",
                    "UNFCCC.family.163.0": "Brazil Biennial Update Report. BUR4",
                    "UNFCCC.family.i00001594.n0000": "Brazil Biennial Update Report. BUR5",
                    "UNFCCC.family.i00002946.n0000": "Brazil National Communication. NC1",
                    "UNFCCC.family.i00002942.n0000": "Brazil National Communication. NC2",
                    "UNFCCC.family.i00002936.n0000": "Brazil National Communication. NC3",
                    "UNFCCC.family.160.0": "Brazil Nationally Determined Contribution. NDC1 (archived Updated submission)",
                    "UNFCCC.family.162.0": "Brazil Nationally Determined Contribution. NDC1 (Archived)",
                    "UNFCCC.family.159.0": "Brazil Nationally Determined Contribution. NDC1 (Second update)",
                    "UNFCCC.family.1762.0": "Brazil, BASIC - Views on the elements for consideration of the outputs component of the first global stocktake",
                    "UNFCCC.family.i00000449.n0000": "Conference Room Paper From SUR countries Brazil, Ecuador, Paraguay and Uruguay. Matters relating to adaptation: report of the Adaptation Committee",
                    "UNFCCC.family.1842.0": "Submission by Brazil on behalf of ABU to the Subsidiary Body for Scientific and Technological Advice and Subsidiary Body for Implementation on the approach to…",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="turkey",
    inputs=request("turkey"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CPR.family.i00006823.n0000": "Climate Change Adaptation Strategy and Action Plan (CCASAP) 2024-2030",
                    "CCLW.family.i00003020.n0000": "Climate Change Mitigation Strategy and Action Plan 2024-2030",
                    "CCLW.family.i00004100.n0000": "Law 7552 - Turkish Climate Law",
                    "UNFCCC.family.i00006564.n0000": "Türkiye Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.i00000390.n0000": "Türkiye's Long-Term Low-Emission Development Strategy. LT-LEDS1",
                },
                two={
                    "CCLW.family.10173.0": "Green Deal Action Plan (approved by Presidential Circular 2021/15)",
                    "CCLW.family.11128.0": "Hydrogen Strategy 2023",
                    "CCLW.family.i00000393.n0000": "Land Degradation Neutrality Report 2016-2030",
                    "CCLW.family.11130.0": "Law No. 7335 ratifying the Paris Agreement",
                    "CCLW.family.i00000413.n0000": "Medium Term Program",
                    "CCLW.family.i00007200.n0000": "National Circular Economy Strategy and Action Plan",
                    "CCLW.family.i00010888.n0000": "National Strategy and Action Plan to Combat Desertification (2024-2030)",
                    "CCLW.family.i00003007.n0000": "Offshore Wind Roadmap",
                    "CCLW.family.i00007220.n0000": "Regulation on Energy Performance in Buildings",
                    "CPR.family.i00007028.n0000": "Roadmap for Renewable Energy to 2035",
                    "UNFCCC.family.1768.0": "Submission by the Republic of Turkiye on Views on Elements for the Consideration of Outputs of the Global Stocktake (GST1)",
                    "CCLW.family.i00009601.n0000": "Sustainable Finance Framework",
                    "CCLW.family.8703.0": "Turkey's National Climate Change Adaptation Strategy and Action Plan",
                    "UNFCCC.family.i00008094.n0000": "Türkiye Biennial Transparency Report. BTR2; National Communications. NC9",
                    "UNFCCC.family.i00007514.n0000": "Türkiye National Inventory Report (NIR). 2026",
                    "UNFCCC.family.1491.0": "Türkiye Nationally Determined Contribution. NDC1",
                    "UNFCCC.family.1492.0": "Türkiye Nationally Determined Contribution. NDC1 (Updated 2023)",
                    "CCLW.family.i00007231.n0000": "Water Efficiency Strategy Document and Action Plan in the Framework of Adaptation to the Changing Climate (2023–2033)",
                },
                one={
                    "CCLW.family.i00007193.n0000": "Ministry of Education Climate Change Action Plan 2022",
                    "CCLW.family.i00007243.n0000": "National Employment Strategy (2025-2028)",
                    "UNFCCC.family.1221.0": 'Statement by the Republic of Turkey regarding the report entitled "National Greenhouse Gas Inventory 2021" of the Greek Cypriot side',
                    "UNFCCC.family.1488.0": "Turkey Biennial Report. BR4",
                    "UNFCCC.family.1489.0": "Turkey National Communication. NC7",
                    "UNFCCC.family.1486.0": "Turkey. 2021 National Inventory Report (NIR)",
                    "UNFCCC.family.1487.0": "Turkey. 2022 National Inventory Report (NIR)",
                    "UNFCCC.family.1490.0": "Turkish greenhouse gas inventory 1990 - 2019",
                    "UNFCCC.family.i00000425.n0000": "Türkiye Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00000160.n0000": "Türkiye National Communication. NC8; Biennial Report. BR5",
                    "UNFCCC.family.i00001980.n0000": "Türkiye National Inventory Report (NIR). 2023",
                    "UNFCCC.family.i00002372.n0000": "Türkiye National Inventory Report (NIR). 2025",
                    "UNFCCC.family.1734.0": "Türkiye. National Communication. NC8; Biennial Report. BR5",
                    "CCLW.family.i00007240.n0000": "Women’s Empowerment Strategy Document and Action Plan (2024–2028)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="colombia",
    inputs=request("colombia"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.i00006779.n0000": "Colombia Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.i00004859.n0000": "Colombia Nationally Determined Contribution. NDC3.0; Adaptation Communication. AC2",
                    "UNFCCC.family.399.0": "Colombia’s Long-Term Climate Strategy – E2050 for meeting the Paris Agreement",
                    "CCLW.family.10612.0": "Law 2169/2021 promoting low-carbon development last amended by Law 2294/2023",
                    "CCLW.family.8699.0": "Law no 1931 establishing guidelines for the management of climate change",
                    "CCLW.family.i00002459.n0000": "National Development Plan 2022-2026",
                    "CCLW.family.9110.0": "National Policy for Climate Change",
                },
                two={
                    "UNFCCC.family.i00007897.n0000": "Colombia Biennial Transparency Report. BTR2; National Communications. NC4",
                    "UNFCCC.family.305.0": "Colombia First NDC (Updated submission)",
                    "UNFCCC.family.i00001226.n0000": "Colombia National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00007904.n0000": "Colombia National Inventory Report (NIR). 2026",
                    "CCLW.family.i00002424.n0000": "Colombia's Green Taxonomy",
                    "CCLW.family.8655.0": "Colombia's National Energy Plan 2022-2052",
                    "CCLW.family.1118.0": "Colombian Low-Carbon Development Strategy",
                    "CCLW.family.9971.0": "CONPES 4023 - New Commitment to the Future of Colombia (stimulus plan)",
                    "CCLW.family.8711.0": "Green Growth Policy",
                    "CCLW.family.i00002449.n0000": "Just Energy Transition Roadmap",
                    "CCLW.family.i00002579.n0000": "Law 2099/2021 - Give provisions for the energy transition and the energy market",
                    "CPR.family.i00005181.n0000": "National climate change policy guidelines",
                    "CCLW.family.9973.0": "National Climate Finance Strategy",
                    "CPR.family.i00001282.n0000": "National Restoration Plan",
                },
                one={
                    "UNFCCC.family.i00000892.n0000": "Colombia Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00003120.n0000": "Colombia Biennial Update Report. BUR1",
                    "UNFCCC.family.308.0": "Colombia Biennial Update Report. BUR2",
                    "UNFCCC.family.311.0": "Colombia Biennial Update Report. BUR3",
                    "UNFCCC.family.i00003124.n0000": "Colombia National Communication. NC1",
                    "UNFCCC.family.i00003127.n0000": "Colombia National Communication. NC2",
                    "UNFCCC.family.312.0": "Colombia National Communication. NC3",
                    "UNFCCC.family.309.0": "Colombia National Inventory Report (NIR). 2019",
                    "UNFCCC.family.310.0": "Colombia National Inventory Report (NIR). 2022",
                    "UNFCCC.family.i00002464.n0000": "Colombia National Inventory Report (NIR). 2024",
                    "UNFCCC.family.304.0": "Colombia Nationally Determined Contribution. NDC1 (Archived)",
                    "CPR.family.i00002598.n0000": "National climate change adaptation plan",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="germany",
    inputs=request("germany"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.8751.0": "Climate Action Plan 2050",
                    "CCLW.family.rtl_113.0": "Federal Climate Adaptation Act (Entwurf eines Bundes-Klimaanpassungsgesetzes, KAnG)",
                    "CCLW.family.9409.0": "Federal Climate Protection Act (KSG), amended by Act 15 July 2024",
                    "CCLW.family.9723.0": "Fuel Emissions Trading Act (BEHG)",
                    "CCLW.family.i00002804.n0000": "German Climate Adaptation Strategy 2024",
                    "CCLW.family.i00004192.n0000": "Germany Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "UNFCCC.family.i00004943.n0000": "Germany's Long-Term Low-Emission Development Strategy. LT-LEDS1",
                    "CCLW.family.2072.0": "Renewable Energy Sources Act (EEG 2023)",
                },
                two={
                    "CCLW.family.i00003177.n0000": "Basic Law for the Federal Republic of Germany",
                    "CCLW.family.i00010026.n0000": "Climate impact and risk assessment for Germany (KWRA 2021)",
                    "CCLW.family.i00010010.n0000": "Federal Action Programme Natural climate protection",
                    "CCLW.family.i00009951.n0000": "German Resource Efficiency Programme III",
                    "CCLW.family.1251.0": "German Strategy for Adaptation to Climate Change (DAS)",
                    "CPR.family.i00005052.n0000": "German strategy to strengthen resilience to disasters: Implementation of the Sendai Framework for Disaster Risk Reduction (2015-2030) - Germ",
                    "CCLW.family.10852.0": "German Sustainable Finance Strategy",
                    "UNFCCC.family.i00000800.n0000": "Germany Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00006631.n0000": "Germany National Adaptation Plan. NAP1",
                    "UNFCCC.family.550.0": "Germany National Communication. NC8; Biennial Report. BR5",
                    "UNFCCC.family.i00007556.n0000": "Germany National Inventory Report (NIR). 2026",
                    "CCLW.family.i00010564.n0000": "Germany's Roadmap for Transitioning Away from Fossil Fuels",
                    "CCLW.family.i00010000.n0000": "Germany’s CAP Strategic Plan 2023-2027",
                    "CCLW.family.10500.0": "Germany’s recovery and resilience plan (DARP)",
                    "CPR.family.i00006861.n0000": "Strategy on climate foreign policy of the government of the Federal Republic of Germany",
                },
                one={
                    "CCLW.family.10794.0": "German Resource Efficiency Programme II",
                    "UNFCCC.family.i00003594.n0000": "Germany Biennial Report. BR1",
                    "UNFCCC.family.i00003590.n0000": "Germany Biennial Report. BR2",
                    "UNFCCC.family.547.0": "Germany Biennial Report. BR3; National Communication. NC7",
                    "UNFCCC.family.546.0": "Germany Biennial Report. BR4",
                    "UNFCCC.family.i00003610.n0000": "Germany National Communication. NC1",
                    "UNFCCC.family.i00003613.n0000": "Germany National Communication. NC2",
                    "UNFCCC.family.i00003616.n0000": "Germany National Communication. NC3",
                    "UNFCCC.family.i00003606.n0000": "Germany National Communication. NC4",
                    "UNFCCC.family.i00003602.n0000": "Germany National Communication. NC5",
                    "UNFCCC.family.i00003598.n0000": "Germany National Communication. NC6",
                    "UNFCCC.family.i00003587.n0000": "Germany National Inventory Report (NIR). 2018",
                    "UNFCCC.family.i00003579.n0000": "Germany National Inventory Report (NIR). 2020",
                    "UNFCCC.family.i00001983.n0000": "Germany National Inventory Report (NIR). 2023",
                    "UNFCCC.family.i00000188.n0000": "Germany National Inventory Report (NIR). 2024",
                    "UNFCCC.family.i00002219.n0000": "Germany National Inventory Report (NIR). 2025",
                    "UNFCCC.family.544.0": "Germany. 2021 National Inventory Report (NIR)",
                    "UNFCCC.family.545.0": "Germany. 2022 National Inventory Report (NIR)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="nigeria",
    inputs=request("nigeria"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.1515.0": "National Policy on Climate Change and Climate Change Policy Response and Strategy",
                    "CCLW.family.10837.0": "Nigeria Energy Transition Plan",
                    "UNFCCC.family.i00000179.n0000": "Nigeria Long-term low greenhouse gas emission development strategies. LT-LEDS2",
                    "UNFCCC.family.i00008036.n0000": "Nigeria National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00004820.n0000": "Nigeria Nationally Determined Contribution. NDC3.0",
                    "CCLW.family.10390.0": "Nigeria's Climate Change Act",
                },
                two={
                    "CPR.family.i00000001.n0000": "Agenda 2050",
                    "CCLW.family.i00006890.n0000": "Electricity Act 2023",
                    "CCLW.family.i00006815.n0000": "Long-Term Vision 2050",
                    "CCLW.family.i00005009.n0000": "National Action Plan on Gender and Climate Change",
                    "CCLW.family.i00006893.n0000": "National Agricultural Technology and Innovation Policy 2022-2027",
                    "CCLW.family.9434.0": "National Gas Policy 2017",
                    "CCLW.family.10153.0": "National Integrated Infrastructure Master Plan",
                    "CCLW.family.9447.0": "National Renewable Energy and Energy Efficiency Policy (NREEEP)",
                    "UNFCCC.family.954.0": "Nigeria Adaptation Communication. AC1",
                    "UNFCCC.family.i00000654.n0000": "Nigeria Biennial Transparency Report. BTR1",
                    "CCLW.family.i00006896.n0000": "Nigeria Climate Change and Health National Adaptation Plan, 2025-2030",
                    "CCLW.family.9488.0": "Nigeria Economic Sustainability Plan",
                    "UNFCCC.family.952.0": "Nigeria National Communication. NC3",
                    "UNFCCC.family.i00002546.n0000": "Nigeria National Inventory Report (NIR). 2024",
                    "UNFCCC.family.948.0": "Nigeria Nationally Determined Contribution. NDC1 (Updated submission)",
                    "CCLW.family.10151.0": "Nigeria's Green Bonds Programme",
                    "UNFCCC.family.i00006860.n0000": "Nigeria's Long-Term Low-Emission Development Strategy. LT-LEDS1",
                    "CCLW.family.1517.0": "Nigerian Biofuel Policy and Incentives",
                    "CPR.family.i00007238.n0000": "Nigerian Carbon Market Activation Policy",
                    "CCLW.family.10203.0": "Nigeria’s National Action Plan to reduce short-lived climate pollutants",
                    "CCLW.family.2027.0": "Regulations on feed-in-tariff for renewable energy sourced electricity in Nigeria 2015",
                },
                one={
                    "CCLW.family.10150.0": "National Policy on the Environment",
                    "UNFCCC.family.950.0": "Nigeria Biennial Update Report. BUR1",
                    "UNFCCC.family.951.0": "Nigeria Biennial Update Report. BUR2",
                    "UNFCCC.family.i00004697.n0000": "Nigeria National Communication. NC1",
                    "UNFCCC.family.i00004700.n0000": "Nigeria National Communication. NC2",
                    "UNFCCC.family.953.0": "Nigeria National Inventory Report (NIR). 2021",
                    "UNFCCC.family.946.0": "Nigeria Nationally Determined Contribution. NDC1 (Archived)",
                    "CCLW.family.1516.0": "Nigeria Vision 2020",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="united kingdom",
    inputs=request("united kingdom"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00002510.n0000": "Clean Power 2030 Action Plan",
                    "CCLW.family.1755.0": "Climate Change Act 2008",
                    "CCLW.family.11174.0": "Net Zero Growth Plan",
                    "CCLW.family.i00009676.n0000": "The Seventh Carbon Budget",
                    "UNFCCC.family.1506.0": "UK Net Zero Strategy: Build Back Greener",
                    "UNFCCC.family.i00000492.n0000": "United Kingdom Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.i00001131.n0000": "United Kingdom National Adaptation Plan. NAP3",
                },
                two={
                    "CCLW.family.9949.0": "Agriculture Act 2020",
                    "CCLW.family.i00010648.n0000": "Biomass Strategy",
                    "CCLW.family.i00001505.n0000": "Energy Act 2023",
                    "CCLW.family.1748.0": "Finance Act 2011",
                    "CCLW.family.9946.0": "Finance Act 2020",
                    "CCLW.family.i00001357.n0000": "Financial Services and Markets Act 2023",
                    "CPR.family.i00007607.n0000": "Solar Roadmap",
                    "UNFCCC.family.1422.0": "The Clean Growth Strategy",
                    "CCLW.family.9948.0": "The Greenhouse Gas Emissions Trading Scheme Order 2020 (S.I. 1265/2020)",
                    "UNFCCC.family.1447.0": "The United Kingdom of Great Britain and Northern Ireland's submission to the United Nations Framework Convention on Climate Change on the fi",
                    "UNFCCC.family.1767.0": "The United Kingdom of Great Britain and Northern Ireland’s submission to the United Nations Framework Convention on Climate Change on elemen",
                    "UNFCCC.family.1848.0": "The United Kingdom of Great Britain and Northern Ireland’s submission to the United Nations Framework Convention on Climate Change on the ap",
                    "UNFCCC.family.1520.0": "United Kingdom Adaptation Communication. AC1",
                    "UNFCCC.family.i00000535.n0000": "United Kingdom Biennial Transparency Report. BTR1",
                    "CPR.family.i00002724.n0000": "United Kingdom national adaptation programme: Making the country resilient to a changing climate",
                    "UNFCCC.family.1527.0": "United Kingdom National Communication. NC8; Biennial Reports. BR5",
                    "UNFCCC.family.i00007612.n0000": "United Kingdom National Inventory Report (NIR). 2026",
                    "UNFCCC.family.1522.0": "United Kingdom Nationally Determine Contribution. NDC1 (Updated to 2030)",
                },
                one={
                    "CCLW.family.9941.0": "Budget 2021",
                    "UNFCCC.family.1519.0": "United Kingdom Adaptation Communication. AC1",
                    "UNFCCC.family.1526.0": "United Kingdom Biennial Report. BR3; National Communication. NC7",
                    "UNFCCC.family.1525.0": "United Kingdom Biennial Report. BR4",
                    "UNFCCC.family.i00001963.n0000": "United Kingdom National Inventory Report (NIR). 2023",
                    "UNFCCC.family.i00002577.n0000": "United Kingdom National Inventory Report (NIR). 2024",
                    "UNFCCC.family.i00002382.n0000": "United Kingdom National Inventory Report (NIR). 2025",
                    "UNFCCC.family.1521.0": "United Kingdom Nationally Determined Contribution. NDC1 (Updated Submission, 2020)",
                    "UNFCCC.family.1523.0": "United Kingdom. 2021 National Inventory Report (NIR)",
                    "UNFCCC.family.1524.0": "United Kingdom. 2022 National Inventory Report (NIR)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="nbsap",
    inputs=request(
        query="nbsap",
        labels=["country::DZA"],
    ),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00003800.n0000": "National Biodiversity Strategy and Action Plan (NBSAP) 2016-2030",
                },
                one={
                    "CCLW.family.i00003875.n0000": "National Action Plan for the Environment and Sustainable Development",
                    "CPR.family.i00005103.n0000": "National action program to combat desertification",
                    "CCLW.family.i00003834.n0000": "National Reforestation Plan",
                    "CCLW.family.i00003803.n0000": "National Strategy for Ecosystem-Based Management of Algeria's Wetlands",
                    "CCLW.family.i00003806.n0000": "National Strategy for Integrated Coastal Zone Management in Algeria",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="argentina (no filters)",
    inputs=request("argentina"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.i00008146.n0000": "Argentina Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.i00002621.n0000": "Argentina's Long-Term Low-Emission Development Strategy. LT-LEDS1",
                    "CCLW.family.9402.0": "Law 27520 on Minimum Budgets for Adaptation and Mitigation to Global Climate Change",
                    "CCLW.family.i00001246.n0000": "National Plan for Mitigation and Adaptation to Climate Change",
                },
                two={
                    "UNFCCC.family.i00000983.n0000": "Argentina Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00001153.n0000": "Argentina National Adaptation Plan. NAP1",
                    "UNFCCC.family.68.0": "Argentina National Communication. NC3",
                    "UNFCCC.family.i00002047.n0000": "Argentina National Inventory Report (NIR). 2024 (to BTR1)",
                    "CCLW.family.i00010071.n0000": "Argentina National REDD+ Strategy",
                    "UNFCCC.family.59.0": "Argentina Nationally Determined Contribution. NDC2 (Updated submission); Adaptation Communication. AC2",
                    "CCLW.family.2067.0": "Creation of the National Climate Change Cabinet - Decree 891/2016",
                    "CPR.family.i00001948.n0000": "Decree 1070/05 Creating the Argentine Carbon Fund",
                    "CCLW.family.i00001697.n0000": "Decree 331/2017",
                    "CCLW.family.9197.0": "Decree 476/2019",
                    "CCLW.family.i00001700.n0000": "Decree 51/2018",
                    "CCLW.family.2008.0": "Law 27191 on Renewable Energy",
                    "CCLW.family.1029.0": "National Decree 1070/05 (2005) Creation of the Argentine Carbon Fund",
                    "CPR.family.i00000019.n0000": "National Strategy for International Climate Financing",
                    "CPR.family.i00000407.n0000": "National Strategy for Sustainable Finance",
                    "CPR.family.i00007275.n0000": "National Strategy for the Development of a Hydrogen Economy",
                    "CPR.family.i00007278.n0000": "New energy consumption subsidy scheme",
                    "CPR.family.i00000064.n0000": "Strategic plan for forestry and industrial forestry 2030",
                    "CCLW.family.10656.0": "Tax Reform Act nr. 27.430",
                },
                one={
                    "UNFCCC.family.i00002628.n0000": "Argentina Biennial Update Report. BUR1",
                    "UNFCCC.family.i00002625.n0000": "Argentina Biennial Update Report. BUR2",
                    "UNFCCC.family.61.0": "Argentina Biennial Update Report. BUR3",
                    "UNFCCC.family.64.0": "Argentina Biennial Update Report. BUR4",
                    "UNFCCC.family.i00001733.n0000": "Argentina Biennial Update Report. BUR5",
                    "UNFCCC.family.i00002634.n0000": "Argentina National Communication. NC2",
                    "UNFCCC.family.67.0": "Argentina National Inventory Report (NIR). 2022",
                    "UNFCCC.family.i00000138.n0000": "Argentina National Inventory Report (NIR). 2024 (to BUR5)",
                    "UNFCCC.family.57.0": "Argentina Nationally Determined Contribution. NDC1 (Archived)",
                    "UNFCCC.family.63.0": "Argentina. National Inventory Report (NIR). 2020",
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
                    "CPR.family.i00006558.n0000": "Agreement announcing the North Pacific Marine and Regional Ecological Management Program (Acuerdo que da a conocer el Programa de Ordenamien",
                    "CPR.family.i00006555.n0000": "Agreement issuing and announcing the marine and regional part of the Marine and Regional Ecological Management Program for the Gulf of Mexic",
                    "CCLW.family.9762.0": "Directive 2014/89/EU establishing a framework for maritime spatial planning",
                    "CCLW.family.i00003317.n0000": "Fourth Comprehensive Plan for Climate Change Response in the Marine and Fisheries Sector",
                    "CCLW.family.i00003508.n0000": "Marine Ecological Environment Protection Plan for the 14th Five-Year Period",
                    "CCLW.family.10910.0": "Marine Strategy Part One: UK updated assessment and Good Environmental Status",
                    "CCLW.family.i00001430.n0000": "Maritime Area Planning Act 2021",
                    "CCLW.family.i00001798.n0000": "National Blue Economy Policy for 2024",
                    "CPR.family.i00006369.n0000": "National Policy on Seas and Coasts of Mexico (Política Nacional de Mares y Costas de México)",
                    "CCLW.family.i00005820.n0000": "Norway’s integrated ocean management plans (Meld. St. 21 2023-2024)",
                    "CCLW.family.i00008938.n0000": "Strategy for Sustainable Development of Viet Nam's Marine Economy to 2030, with a vision to 2045 (2018);",
                    "CCLW.family.i00010651.n0000": "UK Marine Policy Statement",
                },
                two={
                    "CCLW.family.11108.0": "Indonesian Ocean Policy",
                    "CCLW.family.i00003990.n0000": "Law on protection of the marine environment",
                    "CCLW.family.i00005679.n0000": "Maldives National Framework for Management of Protected & Conserved Areas 2024-2029",
                    "CPR.family.i00007474.n0000": "MMAF Regulation No. 1/2025 on the Procedures for Implementing Carbon Economic Value in the Marine Sector",
                    "CCLW.family.i00000735.n0000": "National Oceans Policy of Papua New Guinea 2020-2030",
                    "CCLW.family.i00004005.n0000": "National Strategy for Integrated Coastal Zone Management of Montenegro 2015–2030",
                    "CCLW.family.i00003793.n0000": "National Strategy for the Blue Economy",
                    "CCLW.family.i00001114.n0000": "Republic of Fiji National Ocean Policy 2020-2030",
                    "CCLW.family.i00002318.n0000": "Roadmap for the development of offshore wind and marine energy in Spain",
                    "CCLW.family.10279.0": "Samoa Ocean Strategy (SOS) 2020-2030",
                    "CCLW.family.10258.0": "Seychelles Blue Economy Strategic Policy Framework and Roadmap",
                    "CCLW.family.8482.1": "Sustainable Island Resource Management Zoning Plan",
                    "CCLW.family.10835.0": "Vanuatu's National Ocean Policy",
                },
                one={
                    "CCLW.family.i00004130.n0000": "Expanded National Integrated Protected Areas System Act (RA 11038)",
                    "CCLW.family.i00010140.n0000": "Seychelles’ Protected Areas Policy",
                    "CCLW.family.i00008683.n0000": "Spatial Development Strategy for Slovenia 2050 (RESPR50)",
                    "CCLW.family.i00000284.n0000": "The Environmental Quality Decree of the Netherlands (Besluit kwaliteit leefomgeving, Bkl)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="renewable energy",
    inputs=request(
        query="renewable energy",
        labels=["country::ARG"],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.2008.0": "Law 27191 on Renewable Energy",
                },
                two={
                    "CCLW.family.2007.0": "Law 26.190 Regime for the National Promotion for the Production and Use of Renewable Sources of Electric Energy",
                },
                one={
                    "CPR.family.i00001207.n0000": "Resolution 136 - E/2016 - Renewable Energy Auctions - RenovAr Program",
                    "CCLW.family.9197.0": "Decree 476/2019",
                    "CCLW.family.9197.1": "Decree 548/2019",
                    "CCLW.family.1030.0": "Law 25.019 Declaring a national interest to generate electricity from wind and solar energy",
                    "CCLW.family.11115.0": "Law 27.424 instituting the regime to promote the distributed generation of renewable energy integrated into the public electricity network",
                    "CCLW.family.8589.0": "Law no 27424 creating the Promotion Regime for Distributed Generation of Renewable Energy Integrated in the Public Electricity Grid",
                    "CCLW.family.i00001943.n0000": "Resolution 281-E/2017 (renewable energy market)",
                    "CCLW.family.i00001994.n0000": "Resolution E 202/2016 (renewable energy projects)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="argentina renewable energy",
    inputs=request("argentina renewable energy"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CPR.family.i00001207.n0000": "Resolution 136 - E/2016 - Renewable Energy Auctions - RenovAr Program",
                    "CCLW.family.2007.0": "Law 26.190 Regime for the National Promotion for the Production and Use of Renewable Sources of Electric Energy",
                    "CCLW.family.11115.0": "Law 27.424 instituting the regime to promote the distributed generation of renewable energy integrated into the public electricity network",
                    "CCLW.family.2008.0": "Law 27191 on Renewable Energy",
                    "CCLW.family.8589.0": "Law no 27424 creating the Promotion Regime for Distributed Generation of Renewable Energy Integrated in the Public Electricity Grid",
                },
                two={
                    "CCLW.family.9197.0": "Decree 476/2019",
                    "CCLW.family.9197.1": "Decree 548/2019",
                    "CCLW.family.1028.0": "Law 26.123 (2006) Promotion of Hydrogen Energy",
                    "CCLW.family.10095.0": "National Action Plan for Energy and Climate Change",
                    "CPR.family.i00007275.n0000": "National Strategy for the Development of a Hydrogen Economy",
                    "CCLW.family.i00001943.n0000": "Resolution 281-E/2017 (renewable energy market)",
                    "CPR.family.i00000288.n0000": "Resolution 520/2018 on Regulation of solar thermal heaters",
                    "CCLW.family.i00001994.n0000": "Resolution E 202/2016 (renewable energy projects)",
                },
                one={
                    "UNFCCC.family.i00000983.n0000": "Argentina Biennial Transparency Report. BTR1",
                    "UNFCCC.family.59.0": "Argentina Nationally Determined Contribution. NDC2 (Updated submission); Adaptation Communication. AC2",
                    "UNFCCC.family.i00008146.n0000": "Argentina Nationally Determined Contribution. NDC3.0",
                    "CCLW.family.1025.0": "Decree 140/2007: Presidential decree declaring rational and efficient energy use a national priority",
                    "CCLW.family.i00001697.n0000": "Decree 331/2017",
                    "CPR.family.i00007272.n0000": "Energy Conversion and Efficiency Programme",
                    "CCLW.family.1030.0": "Law 25.019 Declaring a national interest to generate electricity from wind and solar energy",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="transport",
    inputs=request("transport"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00009503.n0000": "Brazil's Adaptation Climate Plan: Sectoral Plan for Transports",
                    "CCLW.family.i00009521.n0000": "Brazil's Mitigation Climate Plan: Sectoral Plan for Transports",
                    "CCLW.family.i00010680.n0000": "Climate adaptation strategy for transport",
                    "CCLW.family.i00004349.n0000": "Decarbonising Transport Action Plan 2022–25",
                    "CCLW.family.10904.0": "Decarbonising Transport: A Better, Greener Britain",
                    "CCLW.family.11149.0": "Future Plan for Transport",
                    "CCLW.family.1157.0": "Green Transport Policy Agreement",
                    "CCLW.family.10349.0": "Green Transport Strategy (2018-2050)",
                    "CCLW.family.i00008795.n0000": "Integrated Transport Planning Act (ZCPN)",
                    "CCLW.family.i00006968.n0000": "Integrated Transport Strategy for the period until 2030",
                    "CCLW.family.i00005712.n0000": "Lithuanian Transport Development Strategy until 2050",
                    "CCLW.family.9410.0": "Mobility orientation law 2019-1428 on transport (LOM)",
                    "CCLW.family.i00006783.n0000": "Namibian Transport Policy 2018-2035",
                    "CPR.family.i00000324.n0000": "National Mitigation Plan for Transport Sector",
                    "CCLW.family.i00002914.n0000": "National Transport Master Plan 2025",
                    "CCLW.family.8691.0": "National Transport Plan 2025–2036 (Meld. St. 14 2023–2024)",
                    "CCLW.family.i00006410.n0000": "National Transport Policy 2018",
                    "CCLW.family.i00001659.n0000": "National Transport Policy 2019-2030",
                    "CCLW.family.i00008971.n0000": "National Transport Policy and Strategy (MININFRA, 2021)",
                    "CCLW.family.8499.0": "National Transport Strategy 2050",
                    "CCLW.family.i00010368.n0000": "National Transport Systems Plan 2026-2037 (Transport 12 Plan)",
                    "CCLW.family.9475.0": "National Urban Transport Policy",
                    "CCLW.family.i00009367.n0000": "Sector Emissions Reduction Plans: Transport and Infrastructure",
                    "CCLW.family.i00009099.n0000": "Strategic Transport Development Plan until 2030",
                    "CCLW.family.i00007379.n0000": "Strategy for Sustainable Transport Development 2030",
                    "CCLW.family.i00006270.n0000": "Sustainable and Smart Mobility Strategy - putting European transport on track for the future",
                    "CPR.family.i00001429.n0000": "Transport 2040 Integrated Strategic Vision",
                    "CCLW.family.i00005578.n0000": "Transport and Infrastructure Net Zero Roadmap and Action Plan",
                    "CCLW.family.i00008792.n0000": "Transport Development Strategy of the Republic of Slovenia Until 2030",
                    "CCLW.family.i00004702.n0000": "Transport Sector Green Growth National Action Plan 2021–2025",
                    "CPR.family.i00007348.n0000": "Transport Sector Mitigation and Adaptation Plan",
                    "CCLW.family.i00001934.n0000": "White Paper on Transport Policy 2021",
                    "CCLW.family.i00003401.n0000": "Work Plan for Promoting the Development of Multimodal Transport and Optimizing the Transport Structure (2021-2025)",
                },
                two={
                    "CCLW.family.i00009465.n0000": "Active Transport Fund",
                    "CCLW.family.8146.0": "Land Transport White Paper",
                    "CCLW.family.4791.0": "Law on Biofuels for Transport",
                    "CCLW.family.i00007010.n0000": "National plan for the development of combined transport in the Republic of Bulgaria until 2030",
                    "CPR.family.i00000073.n0000": "National Transport Plan 2022–2033",
                    "CPR.family.i00000147.n0000": "National Transport Policy",
                    "CCLW.family.i00000723.n0000": "Romanian Transport Master Plan 2016-2030 and 2021-2030 Investment program",
                    "CCLW.family.1365.0": "Smarter Travel - A Sustainable Transport Future: A New Transport Policy for Ireland 2009-2020",
                    "CPR.family.i00002236.n0000": "Transport Adaptation Strategy",
                    "CPR.family.i00000545.n0000": "Transport strategy until 2030 with a forecast up to 2035",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="circular economy",
    inputs=request("circular economy"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00009809.n0000": "Whole of Government Circular Economy Strategy 2026-2028: Accelerating Action",
                    "CCLW.family.i00003487.n0000": "14th Five-Year Plan for the Development of the Circular Economy",
                    "CCLW.family.10651.0": "A new Circular Economy Action Plan for a cleaner and more competitive Europe",
                    "CCLW.family.i00004641.n0000": "Act on Promotion of Transition to Circular Economy and Society",
                    "CCLW.family.i00007807.n0000": "Action Plan for Circular Economy",
                    "CCLW.family.i00006076.n0000": "Australia’s Circular Economy Framework",
                    "CCLW.family.10859.0": "Circular Economy Act (Kreislaufwirtschaftsgesetz - KrWG)",
                    "CCLW.family.i00009851.n0000": "Circular Economy and Miscellaneous Provisions Act 2022",
                    "CCLW.family.i00000057.n0000": "Circular Economy Development Program 2022-2024",
                    "CCLW.family.i00002979.n0000": "Circular Economy National Strategy",
                    "CCLW.family.10088.0": "Circular economy promotion law",
                    "CCLW.family.9757.0": "Circular economy – Strategy for the transition in Sweden",
                    "CCLW.family.i00006800.n0000": "Circular Economy: Action Plan for the Transition of Sweden",
                    "CCLW.family.i00009751.n0000": "Federal Action Plan for a Circular Economy 2021-2024",
                    "CCLW.family.10911.0": "Law 25/2022 on circular economy (LEC)",
                    "CCLW.family.9385.0": "Law n ° 2020-105 of 10 February 2020 relating to the fight against waste and the circular economy",
                    "CCLW.family.rtl_90.0": "Leading the cycle - Finnish road map to a circular economy 2016-2025",
                    "CCLW.family.i00008859.n0000": "National Action Plan to Implement the Circular Economy by 2035",
                    "CCLW.family.9994.0": "National Circular Economy Strategy",
                    "CCLW.family.i00007200.n0000": "National Circular Economy Strategy and Action Plan",
                    "CCLW.family.i00008543.n0000": "National Strategy for the Circular Economy",
                    "CCLW.family.i00005843.n0000": "Norway’s strategy for developing a green, circular economy",
                    "CCLW.family.9756.0": "Spanish Strategy for Circular Economy (España Circular 2030)",
                    "CCLW.family.i00006943.n0000": "Strategy for the transition to a circular economy 2022-2027",
                },
                two={
                    "CCLW.family.i00006282.n0000": "A European Strategy for Plastics in a Circular Economy",
                    "CCLW.family.i00008930.n0000": "Circular Economy Blueprint for Solid Waste in Malaysia 2025-2035",
                    "CCLW.family.i00001653.n0000": "Circular Economy Policy Framework for the Manufacturing Sector in Malaysia",
                    "CCLW.family.i00006803.n0000": "Directive 2022:67 on economic instruments to promote the transition to a circular economy",
                    "CCLW.family.i00001753.n0000": "National Waste Plan 2027 - From Recycling to Circular Economy",
                    "CCLW.family.i00005295.n0000": "Programme for Promoting Green and Circular Economy in the Republic of Moldova 2024-2028",
                    "CCLW.family.i00005047.n0000": "Resolution 26/2023 on Sustainable Consumption and Production, the Circular Economy and Plastics",
                    "CCLW.family.i00005173.n0000": "Roadmap to a circular economy in water and sanitation by 2030 (Hoja de Ruta hacia una economía circular en agua y saneamiento al 2030)",
                    "CPR.family.i00007557.n0000": "Roadmap towards a Circular Economy in Drinking Water and Sanitation by 2030",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="climate resilience",
    inputs=request("climate resilience"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00002940.n0000": "A changing climate – united for a climate-resilient society Meld. St. 26 (2022–2023) Report to the Storting (white paper)",
                    "CCLW.family.9750.0": "Climate Resilience Act, 2018",
                    "CCLW.family.i00007670.n0000": "Climate Resilience and Economic Sustainability Law",
                    "CPR.family.i00002616.n0000": "Climate Resilience Framework",
                    "CCLW.family.i00000027.n0000": "Climate Resilience Strategy and Action Plan",
                    "CCLW.family.10241.0": "Climate Resilience Strategy: Water and Energy",
                    "CCLW.family.9751.0": "Dominica Climate Resilience and Recovery Plan 2020-2030",
                    "CCLW.family.i00008893.n0000": "Green Growth and Climate Resilience Strategy 2023",
                    "CCLW.family.1279.0": "Grenada Strategic Program for Climate Resilience",
                    "CCLW.family.10181.0": "Law No 2021-1104 on the fight on climate change and resilience",
                    "CPR.family.i00003098.n0000": "Law No. 2021-1104 on Climate and Resilience",
                    "CCLW.family.i00004878.n0000": "Local Disaster and Climate Resilience Planning (LDCRP) Guidelines 2017",
                    "CCLW.family.2017.0": "National Climate Resilience and Adaptation Strategy",
                    "CCLW.family.10315.0": "National Climate Resilience Investment Plan",
                    "CCLW.family.4454.0": "Strategic Programme for Climate Resilience",
                    "CCLW.family.1702.0": "Tanzania Agriculture Climate Resilience Plan",
                },
                two={
                    "UNFCCC.family.4.0": "Accompanying information: Australian National Climate Resilience and Adaptation Strategy",
                    "CCLW.family.i00001608.n0000": "Agriculture Climate Resilience Plan 2014 - 2019",
                    "UNFCCC.family.430.0": "Chile's long-term climate strategy - On the road to carbon neutrality and resilience by 2050 at the latest",
                    "CCLW.family.1188.0": "Climate-Resilient Green Economy (CRGE) Strategy",
                    "CCLW.family.10532.9": "Department of Agriculture Action Plan for Climate Adaptation and Resilience",
                    "CCLW.family.10532.10": "Department of Commerce 2021 Climate Action Plan for Adaptation and Resilience",
                    "CCLW.family.10532.1": "Department of Energy 2021 Climate Adaptation and Resilience Plan",
                    "CCLW.family.10532.24": "Department of State Climate Adaptation and Resilience Plan",
                    "CPR.family.i00002808.n0000": "Green growth and climate resilience - National strategy for climate change and low carbon development",
                    "CCLW.family.1602.0": "Green Growth and Climate Resilience - National Strategy on Climate Change and Low Carbon Development",
                    "UNFCCC.family.763.0": "Long-Term Strategy for Low Carbon and Climate Resilience 2050 (Indonesia LTS-LCCR 2050)",
                    "CCLW.family.i00001860.n0000": 'Supreme Decree 4657, authorising a financing agreement for the "Building Climate Resilience in Rural Bolivian Families Programme"',
                    "CCLW.family.i00004612.n0000": "The Financial Administration (Climate Resilience and Development Fund) Regulations (No. 45 of 2023)",
                },
                one={
                    "CCLW.family.10491.0": "Belgium’s recovery and resilience plan",
                    "CCLW.family.4054.0": "Resolution no. 87/2014 (creating the Steering Committee of the project 'Strengthening Capacity of Adaptation and Resilience to Climate Chang",
                    "CCLW.family.i00001863.n0000": 'Supreme Decree 4802, authorising a financing agreement for the "Programme to Support Sustainable Economic Recovery and Climate Change Resili',
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="building codes",
    inputs=request("building codes"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CPR.family.i00000102.n0000": "Building Code updated 2021",
                    "CPR.family.i00001984.n0000": "Building Energy Code (Building Standards - New Building)",
                    "CCLW.family.i00008006.n0000": "Building Regulations 2018 (BR18)",
                    "CPR.family.i00001539.n0000": "Code for Environmental Sustainability of Buildings 3rd Edition",
                    "CCLW.family.i00002491.n0000": "Code on Environmental Sustainability Measures for Existing Buildings (Edition 3.0)",
                    "CPR.family.i00001337.n0000": "Decree n. 2-13-874 approving the general construction regulations setting out the rules for energy performance of buildings and establishing",
                    "CCLW.family.i00003815.n0000": "Decreto Supremo N.° 014-2021-VIVIENDA - Sustainable Construction Code",
                    "CCLW.family.1433.0": "Energy Conservation Code of Practice (R-6)",
                    "CCLW.family.i00004531.n0000": "Environmental Regulations RE2020",
                    "CPR.family.i00006620.n0000": "Legal notice no. 47 approving the National Building Code 2024",
                    "CCLW.family.11050.0": "National Building Code",
                    "CCLW.family.i00009229.n0000": "National Building Code of Canada: 2025",
                    "CPR.family.i00001104.n0000": "National Building Energy Efficiency Code",
                    "CPR.family.i00001557.n0000": "National Energy Code for Buildings",
                    "CCLW.family.i00009232.n0000": "National Energy Code of Canada for Buildings: 2025",
                    "CCLW.family.9646.0": "Philippine Green Building Code (P.D. 1096)",
                    "CCLW.family.i00007597.n0000": 'Regulation 280/2019 on Latvian Building Code LBN 002-19 "Thermal Engineering of Building Enclosing Structures"',
                    "CPR.family.i00001285.n0000": "Regulations on technical requirements for construction works (TEK17)",
                    "CCLW.family.i00010257.n0000": 'The Building Regulations etc. (Amendment) (England) Regulations 2026 ("Future Homes and Buildings Standards")',
                    "CCLW.family.i00006416.n0000": "The Green Building Code of Pakistan (GBCP)",
                },
                two={
                    "CCLW.family.i00007514.n0000": "2025 Cabinet decision approving National Building Code recommendations",
                    "CCLW.family.1759.0": "Code for Sustainable Homes",
                    "CPR.family.i00000464.n0000": "National Building Code (2020)",
                    "CPR.family.i00001782.n0000": "National Building Energy Standard",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="czech adaptation",
    inputs=request("czech adaptation"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.8705.0": "Adaptation strategy to climate change in the Czech Republic",
                    "CCLW.family.i00002791.n0000": "National Climate Change Adaptation Action Plan 2021-2025",
                },
                two={
                    "UNFCCC.family.i00001448.n0000": "Czechia National Communication. NC8; Biennial Report. BR5",
                    "CCLW.family.i00002796.n0000": "State Environmental Policy of the Czech Republic 2030 with outlook to 2050",
                },
                one={
                    "CCLW.family.i00006611.n0000": "Strategic Framework Czech Republic 2030",
                    "CCLW.family.i00006666.n0000": "CAP Strategic Plan (2023-2027)",
                    "UNFCCC.family.372.0": "Czechia Biennial Report. BR3; National Communication. NC7",
                    "UNFCCC.family.i00000868.n0000": "Czechia Biennial Transparency Report. BTR1",
                    "CCLW.family.9498.0": "Czechia National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00004168.n0000": "Czechia Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00006652.n0000": "Operational Programme Environment 2021-2027",
                    "CCLW.family.i00006623.n0000": "State forest policy until 2035",
                    "CCLW.family.i00006693.n0000": "Strategy of the Ministry of Agriculture of the Czech Republic 2030+",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="argentina renewable energy law",
    inputs=request(
        query="argentina renewable energy law",
        labels=["country::ARG"],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.2008.0": "Law 27191 on Renewable Energy",
                },
                two={
                    "CCLW.family.2007.0": "Law 26.190 Regime for the National Promotion for the Production and Use of Renewable Sources of Electric Energy",
                },
                one={
                    "CPR.family.i00001207.n0000": "Resolution 136 - E/2016 - Renewable Energy Auctions - RenovAr Program",
                    "CCLW.family.9197.0": "Decree 476/2019",
                    "CCLW.family.9197.1": "Decree 548/2019",
                    "CCLW.family.1030.0": "Law 25.019 Declaring a national interest to generate electricity from wind and solar energy",
                    "CCLW.family.11115.0": "Law 27.424 instituting the regime to promote the distributed generation of renewable energy integrated into the public electricity network",
                    "CCLW.family.8589.0": "Law no 27424 creating the Promotion Regime for Distributed Generation of Renewable Energy Integrated in the Public Electricity Grid",
                    "CCLW.family.i00001943.n0000": "Resolution 281-E/2017 (renewable energy market)",
                    "CCLW.family.i00001994.n0000": "Resolution E 202/2016 (renewable energy projects)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="disaster",
    inputs=request("disaster"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.9420.0": "Disaster and Emergency Management Act",
                    "CCLW.family.1054.0": "Disaster Management Act",
                    "CCLW.family.i00005693.n0000": "Disaster Management Act (28/2015)",
                    "CCLW.family.9222.0": "Disaster Management Act (No. 17 of 2015)",
                    "CCLW.family.i00004747.n0000": "Disaster Management Act (No. 2 of 2023)",
                    "CCLW.family.8798.0": "Disaster Management Act (No. 57)",
                    "CCLW.family.9422.0": "Disaster Management Act no 13/2010",
                    "CCLW.family.8832.0": "Disaster Management Act of Bhutan",
                    "CCLW.family.8834.0": "Disaster Management Rules and Regulation, 2014",
                    "CCLW.family.8799.0": "Disaster Prevention Basic Plan",
                    "CCLW.family.i00006148.n0000": "Disaster Ready Fund Act 2019",
                    "CCLW.family.8855.0": "Disaster Relief Organization Plan",
                    "CCLW.family.i00010289.n0000": "Disaster Risk Management Act",
                    "CPR.family.i00006867.n0000": "Disaster Risk Management Act (2023-91)",
                    "CCLW.family.i00004615.n0000": "Disaster Risk Management Act 2022",
                    "CCLW.family.8843.0": "Disaster Risk Management Act, 2012",
                    "CCLW.family.8847.0": "Disaster Risk Management Policy",
                    "CCLW.family.i00004881.n0000": "Disaster Risk Reduction National Strategic Action Plan 2018-2030",
                    "CCLW.family.i00000874.n0000": "Fiji: National disaster risk reduction policy",
                    "CPR.family.i00005052.n0000": "German strategy to strengthen resilience to disasters: Implementation of the Sendai Framework for Disaster Risk Reduction (2015-2030) - Germ",
                    "CCLW.family.11062.0": "India's National Disaster Management Plan",
                    "CCLW.family.4950.0": "Law on Disaster Management",
                    "CCLW.family.1466.0": "Law on Disaster Prevention, 2003",
                    "CCLW.family.4982.0": "Law on Disaster Response, Management, and Preparedness",
                    "CPR.family.i00006852.n0000": "Law on Disaster Risk Management",
                    "CCLW.family.i00007497.n0000": "National Disaster Management Plan (NDMP) for 2023-2030",
                    "CCLW.family.8902.0": "National Disaster Management Policy",
                    "CPR.family.i00006843.n0000": "National Disaster Prevention and Mitigation Plan (2021-2027)",
                    "CPR.family.i00005199.n0000": "National disaster response plan (2001)",
                    "CCLW.family.i00002093.n0000": "National Disaster Response Plan (RESPONDE Ec)",
                    "CCLW.family.i00009275.n0000": "National Disaster Risk Management Act 2024",
                    "CCLW.family.8873.0": "National Disaster Risk Management Plan",
                    "CCLW.family.9172.0": "National disaster risk management plan",
                    "CCLW.family.9427.0": "National Disaster Risk Management Plan",
                    "CCLW.family.8845.0": "National Disaster Risk Management Plan",
                    "CPR.family.i00005080.n0000": "National disaster risk reduction strategy",
                    "CCLW.family.1429.0": "National Policy for Disaster Management",
                    "CCLW.family.1732.0": "National Policy for Disaster Preparedness and Management",
                    "CPR.family.i00006513.n0000": "National Policy for Disaster Risk Reduction",
                    "CCLW.family.9651.0": "National Policy on Disaster Management",
                    "CCLW.family.i00009889.n0000": "Strategic Plan of the National Disaster Management Agency 2025-2029",
                    "CCLW.family.9408.0": "The Disaster Management Act, 2005",
                    "CCLW.family.8112.0": "The National Disaster Management Policy",
                    "CCLW.family.9419.0": "The National Plan for Disaster Response",
                },
                two={
                    "CCLW.family.8771.0": "National Strategy for Disaster Resilience",
                    "CCLW.family.i00007234.n0000": "The Ministry of National Education Disaster and Emergency Management Action Plan (2023–2030)",
                },
                one={
                    "CCLW.family.9144.0": "Disaster Management Act",
                    "CCLW.family.8849.0": "National Disaster Plan",
                    "CCLW.family.9690.0": "National Disaster Risk Management Plan 2015",
                    "CCLW.family.9610.0": "The National Strategy for Disaster Risk Management in Nepal 2008",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="loss and damage (no filters)",
    inputs=request("loss and damage"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "UNFCCC.family.i00000443.n0000": "AGN Submission on the WIM",
                    "UNFCCC.family.i00000434.n0000": "EU submission - WIM review",
                    "CCLW.family.i00005232.n0000": "Vanuatu Loss and Damage Policy",
                },
                two={
                    "CCLW.family.8981.0": "Act No. CLXVIII on handling weather-related and other natural risks affecting agricultural production",
                    "UNFCCC.family.i00001153.n0000": "Argentina National Adaptation Plan. NAP1",
                    "CCLW.family.i00008841.n0000": "Circular No. 11/2025/VBHN-BNNMT on Guidelines for Assessment of Climate Change Impacts",
                    "UNFCCC.family.i00000845.n0000": "Ecuador Biennial Transparency Report. BTR1; National Communication. NC5",
                    "UNFCCC.family.i00007945.n0000": "Gambia Nationally Determined Contribution. NDC3.0",
                    "CCLW.family.8971.0": "Law providing for legal conditions of disaster management",
                    "UNFCCC.family.i00008196.n0000": "Libya National Communication. NC1",
                    "CCLW.family.10313.0": "Mujib Climate Prosperity Plan 2022-2041",
                    "CCLW.family.i00001246.n0000": "National Plan for Mitigation and Adaptation to Climate Change",
                    "CCLW.family.8891.0": "Natural Hazards Compensation Act (No. 59 of 2014)",
                    "CCLW.family.10463.0": "Ordinance 65/2014 approving the Regulations for crop insurance and loss compensation, integrated into the Integrated System of Protection against adverse…",
                    "UNFCCC.family.i00000254.n0000": "Panama Biennial Transparency Report. BTR1",
                    "CCLW.family.i00005054.n0000": "Resolution 153/2018 on Losses and Damages in Disasters",
                    "UNFCCC.family.i00000517.n0000": "Vanuatu Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00004847.n0000": "Vanuatu Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.i00006666.n0000": "Viet Nam National Adaptation Plan. NAP1",
                },
                one={
                    "CPR.family.i00006823.n0000": "Climate Change Adaptation Strategy and Action Plan (CCASAP) 2024-2030",
                    "CCLW.family.i00004884.n0000": "Climate Change Financing Framework - A Road Map to Systematically Strengthen Climate Change Mainstreaming into Planning and Budgeting",
                    "UNFCCC.family.i00001623.n0000": "Ecuador National Communication. NC4; Biennial Update Report. BUR2",
                    "CCLW.family.i00005581.n0000": "Fiji National Development Plan 2025-2029 and Vision 2050",
                    "CCLW.family.8801.0": "Fundamental Plan for National Resilience",
                    "CCLW.family.i00004061.n0000": "National Climate Change Research Strategy (2020-2030)",
                    "CCLW.family.9185.0": "Natural Damage Insurance Act",
                    "UNFCCC.family.i00001326.n0000": "Peru National Adaptation Plan. NAP1",
                    "CCLW.family.i00004763.n0000": "Resolution No. 143/2015 on the accounting of loss and damage in the event of a disaster",
                    "CCLW.family.i00004865.n0000": "Response Strategy for Water Resources Management",
                    "CCLW.family.i00001854.n0000": "Supreme Decree 5264, establishing guidelines for the management and access to climate finance",
                    "CCLW.family.i00000432.n0000": "The Netherlands' Global Climate Strategy (Internationale Klimaatstrategie)",
                    "CCLW.family.i00010939.n0000": "Turkey Disaster Risk Reduction Plan (TARAP) (2022-2030)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="planned relocation",
    inputs=request("planned relocation"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00000843.n0000": "Climate Relocation of Communities Trust Fund Act 2019: An act to establish a trust fund for the planned relocation of communities in Fiji th",
                    "CCLW.family.10985.0": "Planned Relocation Guidelines - A framework to undertake climate change related relocation",
                    "CCLW.family.i00000862.n0000": "Standard Operating Procedures for Planned Relocation in the Republic of Fiji",
                },
                two={
                    "CCLW.family.rtl_57.0": "Aotearoa New Zealand's First National Adaptation Plan",
                    "CCLW.family.10190.0": "Climate Change Act 2021",
                    "CCLW.family.i00000847.n0000": "Displacement guidelines: In the context of climate change and disasters",
                    "CCLW.family.i00001622.n0000": "Environment and Climate Adaptation Levy (Climate Relocation of Communities Trust Fund) (Amendment) Regulations 2022",
                    "UNFCCC.family.i00006639.n0000": "Grenada National Adaptation Plan. NAP2",
                    "UNFCCC.family.i00001305.n0000": "Marshall Islands National Adaptation Plan. NAP1",
                    "CCLW.family.8726.0": "National Policy on Climate Change and Disaster-Induced Displacement",
                    "UNFCCC.family.i00001119.n0000": "New Zealand National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00008036.n0000": "Nigeria National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00006661.n0000": "Tuvalu National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00001135.n0000": "United States of America National Adaptation Plan. NAP1",
                },
                one={
                    "CCLW.family.i00010202.n0000": "Agenda 2030: A Pathway for a Resilient and Prosperous Future",
                    "UNFCCC.family.i00007001.n0000": "Antigua and Barbuda National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00007750.n0000": "Benin Nationally Determined Contribution. NDC3.0",
                    "CCLW.family.i00009417.n0000": "Brazil's National Adaptation Strategy (Estratégia Nacional de Adaptação)",
                    "CCLW.family.4981.0": "Climate Change (Management) Act 2015 (No. 19 of 2015)",
                    "CPR.family.i00006823.n0000": "Climate Change Adaptation Strategy and Action Plan (CCASAP) 2024-2030",
                    "UNFCCC.family.i00006974.n0000": "Congo Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.i00008190.n0000": "Côte d'Ivoire National Adaptation Plan. NAP1",
                    "CPR.family.i00000067.n0000": "Electricity Supply Business Plan (Rencana Usaha Penyediaan Tenaga Listrik, RUPTL)",
                    "CCLW.family.i00001005.n0000": "Federal Law No. 10.257/2001 on the Cities Statute",
                    "CCLW.family.i00004843.n0000": "Fifteenth Development Plan (2019/20–2023/24)",
                    "CCLW.family.i00000799.n0000": "Fiji National Climate Finance Strategy (2022)",
                    "UNFCCC.family.i00006538.n0000": "Fiji Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.i00007945.n0000": "Gambia Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.i00007660.n0000": "Ghana National Adaptation Plan. NAP1",
                    "UNFCCC.family.591.0": "Haiti Nationally Determined Contribution. NDC1",
                    "UNFCCC.family.i00007952.n0000": "Madagascar Nationally Determined Contribution. NDC3.0",
                    "UNFCCC.family.i00001313.n0000": "Morocco National Adaptation Plan. NAP1; Adaptation Communication. AC1",
                    "CCLW.family.i00001734.n0000": "National Adaptation Plan of Bangladesh (2023-2050)",
                    "CCLW.family.9622.0": "National Climate Change Policy 2018-2030",
                    "CCLW.family.4734.0": "National Environment & Development Sector Plan 2013 - 2016",
                    "CCLW.family.i00001246.n0000": "National Plan for Mitigation and Adaptation to Climate Change",
                    "CCLW.family.i00001722.n0000": "National Strategy on Internal Displacement Management 2021",
                    "UNFCCC.family.i00007959.n0000": "Samoa National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00004847.n0000": "Vanuatu Nationally Determined Contribution. NDC3.0",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="future generations",
    inputs=request("future generations"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.9622.0": "National Climate Change Policy 2018-2030",
                    "CCLW.family.9203.0": "Wellbeing budget",
                },
                two={
                    "UNFCCC.family.i00000464.n0000": "Canada Nationally Determined Contribution. NDC3.0",
                    "CCLW.family.i00002841.n0000": "Ministry of Finance Strategy on Climate and Nature",
                    "CCLW.family.i00001151.n0000": "National Biodiversity Strategy and Action Plan",
                    "CCLW.family.1169.0": "National Plan for Well Living (2013-2017)",
                    "CCLW.family.9953.0": "National Planning Policy Framework",
                    "CPR.family.i00007419.n0000": "National Sustainable Development Strategy",
                    "CCLW.family.10310.0": "Qatar second national development strategy 2018-2022",
                    "CCLW.family.8652.0": "The 13th Malaysia Plan 2026-2030",
                    "CCLW.family.8489.0": "The Barbados Sustainable Development Policy",
                    "CCLW.family.10243.0": "Vision 2040 for an emerging and prosperous Guinea",
                },
                one={
                    "CCLW.family.4601.0": "Actions For Palau's Future - Medium-Term Development Strategy 2009-2014",
                    "CCLW.family.i00010202.n0000": "Agenda 2030: A Pathway for a Resilient and Prosperous Future",
                    "CCLW.family.i00009637.n0000": "Belgium Update of the Belgian National Energy and Climate Plan 2021-2030 (NECP 2025)",
                    "CCLW.family.9971.0": "CONPES 4023 - New Commitment to the Future of Colombia (stimulus plan)",
                    "CCLW.family.1367.0": "Energy White Papers on 'Delivering a Sustainable Energy Future for Ireland? : The Energy Policy Framework 2007-2020'",
                    "CCLW.family.i00003809.n0000": "EPA New Source Performance Standards and Guidelines for Greenhouse Gas Emissions From Fossil Fuel-Fired Electric Generating Units",
                    "CCLW.family.rtl_14.0": "Future Strategy Research and Innovation",
                    "CCLW.family.8664.0": "Ireland's Transition to a Low Carbon Energy Future 2015-2030",
                    "CCLW.family.i00004212.n0000": "Italy Updated Final National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.i00005616.n0000": "Lithuania's Future Vision: Lithuania 2050",
                    "CCLW.family.i00007489.n0000": "Long-Term Generation Expansion Plan (LTGEP) 2025-2044",
                    "CCLW.family.1317.0": "National Electricity Plan",
                    "CCLW.family.1095.0": "National Energy Plan 2050",
                    "CCLW.family.9645.0": "Philippine Energy Plan 2023-2050",
                    "CCLW.family.i00003215.n0000": "Powering Canada’s Future: A Clean Electricity Strategy",
                    "CCLW.family.9515.0": "Slovakia Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.9517.0": "Spain Integrated National Energy and Climate Plan (NECP). 2021-2030",
                    "CCLW.family.4750.0": "The Agenda for Prosperity: Sierra Leone's Third Generation Poverty Reduction Strategy Paper (2013 - 2018)",
                    "CCLW.family.i00002118.n0000": "The Master Plan for Electricity 2023 – 2032",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name='"future generations"',
    inputs=request(
        query='"future generations"',
        labels=["country::AUS"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                two={
                    "CCLW.family.i00006103.n0000": "National Urban Policy",
                    "CCLW.family.8779.0": "The Reef 2050 Plan",
                },
                one={
                    "CCLW.family.i00006145.n0000": "2024 Integrated System Plan",
                    "UNFCCC.family.83.0": "Australia Adaptation Communication. AC1",
                    "UNFCCC.family.80.0": "Australia Biennial Report. BR3; National Communication. NC7",
                    "UNFCCC.family.i00006505.n0000": "Australia National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00002659.n0000": "Australia National Communication. NC1",
                    "UNFCCC.family.82.0": "Australia National Communication. NC8; Biennial Report. BR5",
                    "UNFCCC.family.i00007759.n0000": "Australia's Long-Term Low-Emission Development Strategy. LT-LEDS3",
                    "CCLW.family.i00006036.n0000": "Australia's Strategy for Nature 2024-2030",
                    "CCLW.family.i00006039.n0000": "Australian Government Drought Plan",
                    "CCLW.family.i00006088.n0000": "Australian Government Green Bond Framework",
                    "CCLW.family.i00006076.n0000": "Australia’s Circular Economy Framework",
                    "CPR.family.i00007299.n0000": "Energy Industry Jobs Plan",
                    "CPR.family.i00000625.n0000": "Federal Budget 2021-22",
                    "CPR.family.i00006596.n0000": "Federal Budget 2024-25",
                    "CPR.family.i00000315.n0000": "Growing a Better Australia – A Billion Trees for Jobs and Growth",
                    "CCLW.family.i00009380.n0000": "Household Energy Upgrades Fund",
                    "CCLW.family.i00006064.n0000": "National Aboriginal and Torres Strait Islander Health Plan 2021-31",
                    "CCLW.family.i00006121.n0000": "National Action Plan to implement the National Disaster Risk Reduction Framework",
                    "CCLW.family.i00006097.n0000": "National Soil Action Plan 2023 to 2028",
                    "CCLW.family.i00006100.n0000": "National Soil Strategy",
                    "CCLW.family.i00006112.n0000": "National Strategy for Food Security in Remote Aboriginal and Torres Strait Islander Communities 2025-2035",
                    "CCLW.family.i00006115.n0000": "Nature Positive Plan: better for the environment, better for business",
                    "CCLW.family.2029.0": "Renewable Energy (Electricity) Act 2000",
                    "CCLW.family.i00009367.n0000": "Sector Emissions Reduction Plans: Transport and Infrastructure",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="human rights",
    inputs=request("human rights"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.10448.0": "Decree 7.037/2009 approving the National Human Rights Program - PNDH-3 and takes other measures",
                    "CCLW.family.10451.0": "Decree 9.571/2018 establishing National Guidelines on Business and Human Rights",
                    "CCLW.family.i00001383.n0000": "Directive (EU) 2024/1760 of the European Parliament and of the Council (the 'Corporate Sustainability Due Diligence Directive' or 'CSDDD')",
                    "CPR.family.i00006471.n0000": "National Action Plan on Human Rights, Gender and Climate Change (PNADHG-CC) [Plan Nacional de Acción de Derechos Humanos, Género y Cambio Cl",
                },
                two={
                    "CPR.family.i00006564.n0000": "Agreement amending the Operating Rules of the Program for the Comprehensive Well-being of Indigenous Peoples for fiscal year 2024 (Acuerdo q",
                    "UNFCCC.family.i00006779.n0000": "Colombia Nationally Determined Contribution. NDC3.0",
                    "CCLW.family.11041.0": "Directive (EU) 2022/2464 amending Regulation (EU) No 537/2014 and others, as regards corporate sustainability reporting (Corporate Sustainab",
                    "CCLW.family.i00004843.n0000": "Fifteenth Development Plan (2019/20–2023/24)",
                    "CPR.family.i00006411.n0000": "General Law on Humanities, Sciences, Technologies and Innovation (LGHCTI) [Ley General en materia de Humanidades, Ciencias, Tecnologías e In",
                    "UNFCCC.family.i00000698.n0000": "Mexico Biennial Transparency Report. BTR1",
                    "CPR.family.i00006447.n0000": "National Agreement for the Human Right to Water and Sustainability (Acuerdo Nacional por el Derecho Humano al Agua y la Sustentabilidad)",
                    "CCLW.family.i00002459.n0000": "National Development Plan 2022-2026",
                    "CCLW.family.10013.0": 'National Development Strategy "Moldova 2030"',
                    "CPR.family.i00007467.n0000": "National Medium-Term Development Plan (RPJMN) 2025-2029",
                    "CCLW.family.i00001246.n0000": "National Plan for Mitigation and Adaptation to Climate Change",
                    "CCLW.family.1169.0": "National Plan for Well Living (2013-2017)",
                    "CCLW.family.10321.0": "National Policy for Women and Second Plan for Gender Equality and Equity of Honduras 2010-2022",
                    "CCLW.family.10276.0": "National Policy on Gender Equality and Rights of Women and Girls 2021-2031",
                    "CCLW.family.i00005182.n0000": "National Strategic Development Plan (PEDN) to 2050 [Plan Estratégico de Desarrollo Nacional (PEDN) al 2050]",
                    "CCLW.family.11042.0": "National Water Plan",
                    "CCLW.family.9647.0": "Philippine Development Plan 2017-2022",
                    "CCLW.family.11155.0": "Strategy for Sweden's Support for Democracy, Human Rights and the Environment in Russia (2020-2024)",
                    "UNFCCC.family.i00000091.n0000": "Sweden National Communication. NC8.",
                    "CCLW.family.i00004787.n0000": "The Sixteenth Plan (Fiscal Year 2024/25 - 2028/29)",
                    "CCLW.family.i00005144.n0000": 'Updated Strategic Plan for National Development to 2050 ("PEDN al 2050") [Plan Estratégico de Desarrollo Nacional al 2050 actualizado ("PEDN',
                },
                one={
                    "CCLW.family.10740.0": "Accelerated Growth and Sustainable Development Strategy (SCA2D) 2018-2021",
                    "CCLW.family.1262.0": "Ghana Shared Growth And Development Agenda; Agenda II, 2014-2017",
                    "CPR.family.i00002739.n0000": "India's human resource plan for disaster management capacity building",
                    "CCLW.family.9982.0": "Law No. 589-16 that creates the National System for Food and Nutrition Sovereignty and Security in the Dominican Republic",
                    "CCLW.family.4824.0": "National Strategy for Growth and Reduction of Poverty II",
                    "CCLW.family.i00003916.n0000": "National Strategy for Strengthening Human Resources, Learning and Skills Development to Foster Green, Low Emission and Climate-Resilient Dev",
                    "CCLW.family.8455.0": "National Strategy for Sustainable Development to 2030",
                    "CCLW.family.i00001347.n0000": "Regulation (EU) 2023/1542 of the European Parliament and of the Council of 12 July 2023 concerning batteries and waste batteries (New Batter",
                    "CCLW.family.rtl_105.0": "Rule on Prudence and Loyalty in Selecting Plan Investments and Exercising Shareholder Rights, Amending the Investment Duties Regulation unde",
                    "CPR.family.i00000413.n0000": "Strengthening Environmental Protection for a Healthier Canada Act (S.C. 2023, c. 12)",
                    "CCLW.family.i00001911.n0000": 'Supreme Decree 2167 approving the national "Food and Nutrition Policy"',
                    "CCLW.family.i00007237.n0000": "Türkiye Child Rights Strategy Document and Action Plan (2023–2028)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="loss and damage (IDN)",
    inputs=request(
        query="loss and damage",
        labels=["country::IDN"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                two={
                    "UNFCCC.family.i00000774.n0000": "Indonesia Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00006643.n0000": "Indonesia National Adaptation Plan. NAP1",
                    "UNFCCC.family.i00006067.n0000": "Indonesia Nationally Determined Contribution. NDC3.0",
                },
                one={
                    "UNFCCC.family.1785.0": "Indonesia - Views on Elements for the Consideration of Outputs of the Global Stocktake",
                    "UNFCCC.family.i00003844.n0000": "Indonesia National Inventory Report (NIR). 2024",
                    "UNFCCC.family.417.0": "Indonesia Nationally Determined Contribution. NDC2.0",
                    "UNFCCC.family.763.0": "Long-Term Strategy for Low Carbon and Climate Resilience 2050 (Indonesia LTS-LCCR 2050)",
                    "CCLW.family.10876.0": "Presidential Regulation No. 110 of 2025 on Implementation of Carbon Economic Value Instruments and National Greenhouse Gas Emission Control",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="sonatrach",
    inputs=request("sonatrach"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "CCLW.family.i00000451.n0000": "Law No. 19-13 Governing hydrocarbon activities",
                },
                two={
                    "UNFCCC.family.i00000995.n0000": "Algeria Biennial Transparency Report. BTR1",
                    "UNFCCC.family.i00001567.n0000": "Algeria Biennial Update Report. BUR1",
                    "UNFCCC.family.i00000082.n0000": "Algeria National Communication. NC3",
                    "UNFCCC.family.i00000044.n0000": "Algeria National Inventory Report (NIR). 2023",
                    "UNFCCC.family.i00002434.n0000": "Algeria National Inventory Report (NIR). 2024",
                },
                one={
                    "UNFCCC.family.i00002599.n0000": "Algeria National Communication. NC1",
                    "UNFCCC.family.22.0": "Algeria National Communication. NC2",
                    "CCLW.family.i00003837.n0000": "Economic Recovery Plan 2020-2024",
                    "UNFCCC.family.i00003440.n0000": "European Union National Communication. NC4",
                    "CCLW.family.i00000441.n0000": "Feed-in tariff (FIT) for cogeneration energy",
                    "CCLW.family.i00003777.n0000": "Government Action Plan for the Implementation of the President's Programme",
                    "CCLW.family.i00003840.n0000": "Inter-ministerial decree establishing the agrifood technology research centre (8 September 2021)",
                    "CCLW.family.i00003875.n0000": "National Action Plan for the Environment and Sustainable Development",
                    "CCLW.family.1385.0": "National Energy Strategy",
                    "CCLW.family.i00003793.n0000": "National Strategy for the Blue Economy",
                    "UNFCCC.family.i00002540.n0000": "Niger National Inventory Report (NIR). 2024",
                    "UNFCCC.family.1030.0": "Portugal National Communication. NC8; Biennial Report BR5",
                    "CCLW.family.i00000454.n0000": "Presidential Decree No. 22-122 creating a High Energy Council",
                    "CCLW.family.i00000436.n0000": "Renewable Energy and Efficiency Development Plan (PEREE) 2015-2030",
                    "CCLW.family.1004.0": "Renewable Energy and Energy Efficiency Development Plan (2011-2030)",
                    "CCLW.family.1002.0": "The National Climate Plan",
                },
            ),
        ),
    ],
)
