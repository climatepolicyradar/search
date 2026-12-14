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
            *label_filters("category::Multilateral Climate Fund project"),
            FieldFilter.not_contains("labels.value.type", "subdivision"),
            *label_filters(*labels),
        ),
        page_size=20,
        msm=MSM,
    )


dataset = Dataset[DocumentsRequest, SearchResponse[SearchResult], dict[str, str]](
    name="documents_mcf",
    cases=[],
)

dataset.add_case(
    name="5567",
    inputs=request("5567"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.5567.0": "Adapting Community Forestry Landscapes and Associated Community Livelihoods to a Changing Climate, in Particular an Increase in the Frequenc",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="27920",
    inputs=request("27920"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GCF.family.FP278.27920": "Adaptation of agricultural value chains to climate change in Madagascar – PrAda 2+",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="adaptation for water access and resilience in ewaso nyiro river basin",
    inputs=request(
        "adaptation for water access and resilience in ewaso nyiro river basin"
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "AF.family.i00000276.n0000": "Adaptation for Water Access and Resilience in Ewaso Nyiro River Basin",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="egypt oasis project climate change adaptation to improve livelihoods in siwa oasis (ccailso)",
    inputs=request(
        "egypt oasis project climate change adaptation to improve livelihoods in siwa oasis (ccailso)"
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "AF.family.i00000268.n0000": "Egypt Oasis Project Climate Change Adaptation to Improve Livelihoods in Siwa Oasis (CCAILSO)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="ha ta tukari, “water our life”: towards universal drinking water coverage for 21 communities of the wixarika nation",
    inputs=request(
        "ha ta tukari, “water our life”: towards universal drinking water coverage for 21 communities of the wixarika nation"
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "AF.family.i00000264.n0000": "Ha Ta Tukari, “Water our Life”: Towards Universal Drinking Water Coverage for 21 Communities of the Wixarika Nation",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="sap033",
    inputs=request("sap033"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GCF.family.SAP033.27670": "Enhancing Climate Information Systems for Resilient Development in Sierra Leone",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="cambodia",
    inputs=request(
        query="cambodia",
        labels=[
            "category::Multilateral Climate Fund project",
            "country::KHM",
            "activity_status::Under implementation",
            "agent::Green Climate Fund",
        ],
    ),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GCF.family.FP274.29350": "Building the Climate Resilience of Children and Communities through the Education Sector (BRACE)",
                    "GCF.family.FP228.27310": "Cambodian Climate Financing Facility",
                    "GCF.family.FP270.28620": "Climate Adaptive Irrigation and Sustainable Agriculture for Resilience (CAISAR) in Cambodia",
                    "GCF.family.FP076.16520": "Climate-Friendly Agribusiness Value Chains Sector Project",
                    "GCF.family.SAP058.25220": "Local Governments and Climate Change III (LGCC-3)",
                    "GCF.family.FP199.23210": "Public-Social-Private Partnerships for Ecologically-Sound Agriculture and Resilient Livelihood in Northern Tonle Sap Basin (PEARL)",
                },
                two={
                    "GCF.family.FP156.24590": "ASEAN Catalytic Green Finance Facility (ACGF): Green Recovery Program",
                    "GCF.family.FP240.25130": "Collaborative R&DB Programme for Promoting the Innovation of Climate Technopreneurship",
                    "GCF.family.FP215.24850": "Community Resilience Partnership Program",
                    "GCF.family.FP152.18730": "Global Subnational Climate Fund (SnCF Global) – Equity",
                    "GCF.family.FP151.24780": "Global Subnational Climate Fund (SnCF Global) – Technical Assistance (TA) Facility",
                    "GCF.family.FP258.29450": "Multi-country Project Advancing Early Warnings for All (EW4All)",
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
                    "CIF.family.XCTFID017A.0": "Geothermal Clean Energy Investment Project",
                    "GEF.family.3296.0": "Geothermal Power Generation Development Program",
                    "GCF.family.FP083.19610": "Indonesia Geothermal Resource Risk Mitigation Project",
                    "GCF.family.FP130.21910": "Indonesia REDD-plus RBP for results period 2014-2016",
                    "CIF.family.XCTFPF005A.0": "Indonesia: Indonesia Electricity Network Transformation (I-ENET) Program",
                    "GCF.family.FP248.25640": "Land-based Mitigation and Adaptation through a Jurisdictional Approach in West Kalimantan",
                    "CIF.family.XACTID001A.0": "PT SMI Early Retirement Program (Technical Assistance Component)",
                },
                two={
                    "GEF.family.10459.0": "Accelerating cleantech innovation and entrepreneurship in start-ups and SMEs in Indonesia",
                    "AF.family.AF00000194.0": "Adapting to Climate Change through Sustainable Integrated Watershed Governance in Indigenous People of Ammatoa Kajang Customary Area in Bulu",
                    "GEF.family.9493.0": "Advancing Indonesia’s Lighting Market to High Efficient Technologies (ADLIGHT)",
                    "AF.family.i00000174.n0000": "Building Climate Resilient District in Indonesia: Case of Sigi District",
                    "GCF.family.SAP070.27890": "Building Flood Resilient Community through Adaptive Livelihood and Runoff Management in Petanglong Area of Central Java Province of Indonesi",
                    "AF.family.AF00000189.0": "EMBRACING THE SUN: Redefining Public Space as a Solution for the Effects of Global Climate Change in Indonesia&#8217;s Urban Areas",
                    "GEF.family.313.0": "Enabling Activity to Prepare the National Communication of Indonesia to the UNFCCC",
                    "GEF.family.10641.0": "Enhancing Readiness for the Transition to Electric Vehicles in Indonesia (ENTREV)",
                    "GEF.family.9115.0": "IBRD Geothermal Energy Upstream Development Project",
                    "GEF.family.10494.0": "Indonesia Sustainable Cities Impact Program",
                    "GEF.family.11095.0": "Indonesia’s Net-Zero and Nature-Positive Acceleration through Integrated Actions in the Energy and Industrial Sectors",
                    "GEF.family.9239.0": "Integrated Management of Peatland Landscapes in Indonesia (IMPLI)",
                    "GEF.family.11422.0": "Lake Ecosystem Restoration in Indonesia through Integrated Governance, Landscape, and Community-based Approaches.",
                    "GEF.family.5520.0": "Large Enterprises Energy Efficiency Project",
                    "GEF.family.4899.0": "Promoting Energy Efficiency for Non-HCFC Refrigeration and Air Conditioning (PENHRA)(RESUBMISSION)",
                    "GEF.family.89.0": "Renewable Energy Small Power Project (RESPP)",
                    "GEF.family.10510.0": "Seventh Operational Phase of the GEF Small Grants Programme in Indonesia",
                    "GEF.family.9086.0": "Sixth Operational Phase of the GEF Small Grants Programme in Indonesia",
                    "GEF.family.119.0": "Solar Home Systems (SHS)",
                    "GEF.family.12266.0": "Strengthening Indonesia’s Preparation on Second and Third Biennial Transparency Reports to the UNFCCC (BTR 2 and BTR3 Indonesia)",
                    "GEF.family.10238.0": "Strengthening Sustainability in Commodity and Food-Crop Value Chains, Land Restoration and Land Use Governance through Integrated Landscape",
                    "GEF.family.10308.0": "Strengthening the Capacity of Institutions in Indonesia to comply with the Transparency Requirements of the Paris Agreement (CBIT)",
                    "GCF.family.FP196.24630": "Supporting Innovative Mechanisms for Industrial Energy Efficiency Financing in Indonesia with Lessons for Replication in other ASEAN Member",
                    "AF.family.i00000171.n0000": "Sustainable Landscape Governance; Towards Climate Resilience of Community in Tempe Lake Ecosystem",
                    "GEF.family.11229.0": "Sustainable Livestock Production to Support Resilient Food Systems, Environment and Rural Livelihoods in Indonesia",
                    "GEF.family.5764.0": "Sustainable Management of Peatland Ecosystems in Indonesia (SMPEI)",
                    "CIF.family.XFIPTAF04A.0": "TAF: Scaling-Up Green and Sustainable Finance for Indonesia’s Energy Sector in Indonesia",
                    "CIF.family.XACTID013A.0": "WOLCOT : Indonesia Grant Proposal - Women at Work in Renewable Energy: Building Green Skills and Jobs in Sawahlunto",
                },
                one={
                    "CIF.family.XPCRTAF14A.0": "Regional: TAF: Boosting Green and Resilient Recoveries in Southeast Asia through Advancing Circular Economy on Marine Plastics - Southeast Asia Marine Plastics…",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="tuvalu",
    inputs=request("tuvalu"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.10926.0": "Ecosystem based adaptation for improved livelihood in Tuvalu",
                    "GEF.family.4714.0": "Effective and Responsive Island-level Governance to Secure and Diversify Climate Resilient Marine-based Coastal Livelihoods and Enhance Clim",
                    "GEF.family.10788.0": "Increasing Access to Renewable Energy in Tuvalu",
                    "GEF.family.3694.0": "Increasing Resilience of Coastal Areas and Community Settlements to Climate Change",
                    "GCF.family.FP015.14020": "Tuvalu Coastal Adaptation Project (TCAP)",
                    "GEF.family.12160.0": "Tuvalu Rural Electrification Fund (TREF)",
                },
                two={
                    "GEF.family.8018.0": "Building Resilience of Health Systems in Pacific Island LDCs to Climate Change",
                    "GEF.family.10173.0": "Climate Resilient Urban Development in the Pacific",
                    "GEF.family.5037.0": "CPDP: Climate Proofing Development in the Pacific",
                    "GCF.family.FP147.20710": "Enhancing Climate Information and Knowledge Services for resilience in 5 island countries of the Pacific Ocean",
                    "GEF.family.9220.0": "Facilitation of the Achievement of Sustainable National Energy Targets of Tuvalu (FASNETT)",
                    "GEF.family.10742.0": "Funafuti Water and Sanitation Project",
                    "GEF.family.1969.0": "National Adaptation Programme of Action (NAPA)",
                    "GEF.family.4000.0": "PAS: Low Carbon-Energy Islands - Accelerating the Use of Energy Efficient and Renewable Energy Technologies in Tuvalu, Niue and Nauru",
                    "GEF.family.11974.0": "Preparation of Biennial Transparency Reports (BTRs) and National Communications (NCs) to the United Nations Framework Convention on Climate",
                    "GEF.family.5550.0": "R2R Implementing a Ridge to Reef Approach to Protect Biodiversity and Ecosystem Functions",
                    "CIF.family.XPCRTAF17A.0": "Regional: TAF: Adaptation - Building Back Better from COVID-19 as part of ADB Technical Assistance (TA) 6683 – Support to Climate Resilient",
                },
                one={
                    "GCF.family.FP259.22230": "Adapting tuna-dependent Pacific Island communities and economies to climate change",
                    "GEF.family.10986.0": "Blue Pacific Finance Hub: Investing in Resilient Pacific SIDS Ecosystems and Economies",
                    "GEF.family.11726.0": "Eighth Operational Phase of the GEF Small Grants Programme (Tranche 2)",
                    "GEF.family.850.0": "Expedited Financing of Climate Change Enabling Activities (Phase II) - PICCAP",
                    "GEF.family.9857.0": "GEF SGP Sixth Operational Phase- Strategic Implementation using STAR Resources, Tranche 2 (Part IV)",
                    "GEF.family.3101.0": "Pacific Adaptation to Climate Change Project (PACC)",
                    "GEF.family.336.0": "Pacific Islands Climate Change Assistance Project (PICCAP)",
                    "GEF.family.2699.0": "Pacific Islands Greenhouse Gas Abatement through Renewable Energy Project (PIGGAREP)",
                    "GEF.family.1058.0": "Pacific Islands Renewable Energy Programme (PIREP)",
                    "GEF.family.3420.0": "PAS GEF Pacific Alliance for Sustainability",
                    "GEF.family.5395.0": "R2R- Pacific Islands Ridge-to-Reef National Priorities – Integrated Water, Land, Forest and Coastal Management to Preserve Biodiversity, Eco",
                    "GEF.family.10171.0": "Technology Needs Assessments (TNA) Phase IV",
                    "GEF.family.4794.0": "Umbrella Programme for National Communication to the UNFCCC",
                    "GEF.family.11500.0": "Umbrella Programme for the Preparation of Biennial Transparency Reports (BTRs) to the United Nations Framework Convention on Climate Change",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="mexico",
    inputs=request("mexico"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.11091.0": "Accelerating action to achieve a net-zero, nature-positive and climate-just Mexico (Mexico Net-zero)",
                    "GCF.family.FP236.26690": "Basin Approach for Livelihood Sustainability through Adaptation Strategies (BALSAS)",
                    "CIF.family.XCTFMX053A.0": "Ecocasa Program (Mexico Energy Efficiency Program Part II)",
                    "CIF.family.XCTFMX049A.0": "Efficient Lighting and Appliances Project",
                    "GEF.family.4229.0": "Fifth National Communication to the UNFCCC",
                    "GEF.family.4353.0": "Fifth Operational Phase of the GEF Small Grants Program in Mexico",
                    "CIF.family.XFIPMX007A.0": "Forests and Climate Change Project",
                    "GEF.family.10955.0": "Mexico´s Seventh National Communication (7NC) and First Biennial Transparency Report (1BTR) to UNFCCC",
                    "GEF.family.10506.0": "Mexico´s Third Biennial Update Report (BUR3)",
                    "GEF.family.12063.0": "Mexico’s first national policy for deforestation-free and low-emission: transforming the livestock sector",
                    "GCF.family.SAP023.22810": "River Restoration for Climate Change Adaptation (RIOS)",
                    "GCF.family.SAP049.26280": "Sustainable Communities for Climate Action in the Yucatán Peninsula (ACCIÓN)",
                    "CIF.family.XCTFMX048A.0": "Urban Transport Transformation Project",
                },
                two={
                    "GEF.family.1284.0": "Action Plan for Removing Barriers to the Full-scale Implementation of Wind Power",
                    "GEF.family.931.0": "Demonstration Project of Hydrogen Fuel Cell Buses and an Associated System for Hydrogen Supply in Mexico City, Phase I",
                    "CIF.family.XCTFMX712A.0": "DPSP III: Program to Support Economic Recovery in Mexico",
                    "GEF.family.11249.0": "Ecosystem restoration and sustainable livelihoods in the Biocultural Corridor of the Central West of Mexico (COBIOCOM)",
                    "CIF.family.XCTFMX001A.0": "GESP: Program to Support Economic Recovery in Mexico",
                    "GEF.family.3142.0": "Grid-connected Photovoltaic Project",
                    "AF.family.i00000264.n0000": "Ha Ta Tukari, “Water our Life”: Towards Universal Drinking Water Coverage for 21 Communities of the Wixarika Nation",
                    "GEF.family.12.0": "Hybrid Solar Thermal Power Plant",
                    "GEF.family.9649.0": "Implementation of Projects Prioritized by the Sustainable and Emerging Cities Program in Three Mexican Cities",
                    "GEF.family.2611.0": "Integrated Energy Services for Small Localities of Rural Mexico",
                    "GEF.family.1900.0": "Large Scale Renewable Energy Development Project",
                    "GEF.family.4116.0": "Lighting and Appliances Efficiency Project",
                    "GEF.family.9564.0": "Mexico Municipal Energy Efficiency Project (PRESEM)",
                    "GEF.family.3537.0": "Mexico Rural Development",
                    "GEF.family.5387.0": "Mexico Sustainable Energy Technology Development",
                    "GEF.family.12130.0": "Mexico’s Second Biennial Transparency Report (BTR2) and the combined Eight National Communication and the Third Biennial Transparency Report",
                    "GEF.family.11121.0": "ORIGEN: Restoring Watersheds for Ecosystems and Communities",
                    "GEF.family.10504.0": "Seventh Operational Phase of the GEF Small Grants Programme in Mexico",
                    "GEF.family.4149.0": "SFM Mitigating Climate Change through Sustainable Forest Management and Capacity Building in the Southern States of Mexico (States of Campec",
                    "GEF.family.9167.0": "Sixth Operational Phase of the GEF Small Grants Programme in Mexico",
                    "GEF.family.9555.0": "Sustainable Productive Landscapes",
                    "CIF.family.XSRETAF23A.0": "TAF: Supporting city climate investments to promote green and resilient Covid-19 recovery in Mexico",
                    "GEF.family.10031.0": "Transparency under the Paris Agreement: National and Subnational Contribution and Tracking towards Mexico’s NDC",
                    "GEF.family.4132.0": "TT-Pilot (GEF 4): Promotion and Development of Local Wind Technologies in Mexico",
                },
                one={
                    "CIF.family.XSRETAF05A.0": "Regional: TAF: Enhancing the financial regulatory framework and financial approaches for promoting Energy Efficiency and Distributed Generation Investments…",
                    "CIF.family.XFIPTAF06A.0": "Regional: TAF: Unlocking institutional investors’ participation in local Green bond markets and direct investments in Brazil, Colombia, Mexico, and Peru (Latin…",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="gef",
    inputs=request("gef"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.i00000061.n0000": "Assessment Guidelines for GEF Agencies' Compliance with the GEF Minimum Fiduciary Standards",
                    "GEF.family.i00000057.n0000": "Assessment Guidelines for GEF Agencies’ Compliance with Policies on Safeguards, Gender Equality, and Stakeholder Engagement",
                    "GEF.family.11285.0": "Eighth Operational Phase of the GEF Small Grants Programme (Part 1)",
                    "GEF.family.i00000004.n0000": "Fee Policy for GEF Partner Agencies",
                    "GEF.family.4560.0": "Fifth Operational Phase of the GEF Small Grants Program in Brazil",
                    "GEF.family.4382.0": "Fifth Operational Phase of the GEF Small Grants Programme",
                    "GEF.family.i00000064.n0000": "GEF Blended Finance Global Program and Non-Grant Instruments Policy Update",
                    "GEF.family.i00000079.n0000": "GEF Risk Appetite",
                    "GEF.family.i00000031.n0000": "Guidelines on the GEF-8 Results Measurement Framework",
                    "GEF.family.i00000054.n0000": "Monitoring Agency Compliance with GEF Policies",
                    "GEF.family.i00000082.n0000": "Rules of Procedure for the GEF Assembly",
                    "GEF.family.i00000087.n0000": "Rules of Procedure for the GEF Council",
                    "GEF.family.10125.0": "Seventh Operational Phase of the GEF Small Grants Programme in India",
                    "GEF.family.10363.0": "Seventh Operational Phase of the GEF Small Grants Programme in Malaysia",
                    "GEF.family.9205.0": "Sixth Operational Phase of the GEF Small Grants Programme in Kazakhstan",
                    "GEF.family.9167.0": "Sixth Operational Phase of the GEF Small Grants Programme in Mexico",
                    "GEF.family.9093.0": "Sixth Operational Phase of the GEF Small Grants Programme in Sri Lanka",
                    "GEF.family.9558.0": "Sixth Operational Phase of the GEF Small Grants Programme in Thailand",
                },
                two={
                    "GEF.family.11303.0": "Amplifying the impact of the “Challenge Programme for Adaptation Innovation” of the Global Environment Facility through learning and knowled",
                    "GEF.family.11122.0": "Ecosystem Restoration Global Coordination Project",
                    "GEF.family.11726.0": "Eighth Operational Phase of the GEF Small Grants Programme (Tranche 2)",
                    "GEF.family.11252.0": "GEF 8: Blue Green Islands Integrated Programme for the Seychelles Child Project",
                    "GEF.family.5800.0": "GEF UNIDO Cleantech Programme for SMEs",
                    "GEF.family.5145.0": "GEF UNIDO Cleantech Programme for SMEs",
                    "GEF.family.5553.0": "GEF UNIDO Cleantech Programme for SMEs",
                    "GEF.family.5146.0": "GEF UNIDO Cleantech Programme for SMEs in Malaysia",
                    "GEF.family.5505.0": "GEF UNIDO Cleantech Programme for SMEs in Turkey",
                    "GEF.family.2609.0": "GEF-World Bank-China Urban Transport Partnership Program (CUTPP)",
                    "GEF.family.i00000120.n0000": "Green Mobility Financing Facility for Africa",
                    "GEF.family.11671.0": "Green Mobility Financing Facility for Africa",
                    "GEF.family.10766.0": "IFC-GEF Hotel Green Revitalization Program (HGRP)",
                    "GEF.family.11499.0": "Inclusive GEF Assembly Challenge Programme in Developing Countries",
                    "GEF.family.11498.0": "Inclusive GEF Assembly Challenge Programme in Least Developed Countries (LDCs)",
                    "GEF.family.3420.0": "PAS GEF Pacific Alliance for Sustainability",
                    "GEF.family.9768.0": "PRC-GEF Partnership Program for Sustainable Agricultural Development",
                    "GEF.family.10843.0": "Regional Child Project under the GEF Africa Mini-grids Program",
                    "GEF.family.4909.0": "Stabilizing GHG Emissions from Road Transport Through Doubling of Global Vehicle Fuel Economy: Regional Implementation of the Global Fuel Economy Initiative…",
                    "GEF.family.4421.0": "The GEF Earth Fund: Global Market Transformation for Efficient Lighting",
                    "GEF.family.4031.0": "TT-Pilot (GEF-4)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="adaptation (Multilateral Climate Fund project, SSF, Green Climate Fund)",
    inputs=request(
        query="adaptation",
        labels=[
            "category::Multilateral Climate Fund project",
            "region::SSF",
            "agent::Green Climate Fund",
        ],
    ),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GCF.family.SAP025.22550": "Adaptation of agricultural production systems in Coastal Areas of Northwest Guinea-Bissau",
                    "GCF.family.FP278.27920": "Adaptation of agricultural value chains to climate change in Madagascar – PrAda 2+",
                    "GCF.family.FP220.27510": "Africa Rural Climate Adaptation Finance Mechanism (ARCAFIM) for East Africa region",
                    "GCF.family.FP122.20370": "Blue Action Fund (BAF): GCF Ecosystem Based Adaptation Programme in the Western Indian Ocean",
                    "GCF.family.SAP042.27790": "Building climate resilience by linking climate adaptation and social protection through decentralised planning in Mozambique (LINK)",
                    "GCF.family.FP181.24530": "CRAFT - Catalytic Capital for First Private Investment Fund for Adaptation Technologies in Developing Countries",
                    "GCF.family.FP158.17830": "Ecosystem-Based Adaptation and Mitigation in Botswana’s Communal Rangelands",
                    "GCF.family.FP135.20260": "Ecosystem-based Adaptation in the Indian Ocean – EBA IO",
                    "GCF.family.FP238.26620": "Ecosystems-based Adaptation for resilient Watersheds and Communities in Malawi (EbAM)",
                    "GCF.family.FP024.15150": "Empower to Adapt: Creating Climate-Change Resilient Livelihoods through Community-Based Natural Resource Management (CBNRM) in Namibia",
                    "GCF.family.SAP005.19070": "Enhanced climate resilience of rural communities in central and north Benin through the implementation of ecosystem-based adaptation (EbA) i",
                    "GCF.family.SAP019.20620": "Gums for Adaptation and Mitigation in Sudan (GAMS): Enhancing adaptive capacity of local communities and restoring carbon sink potential of",
                    "GCF.family.FP011.13430": "Large-scale Ecosystem-based Adaptation in The Gambia: developing a climate-resilient, natural resource-based economy",
                    "GCF.family.SAP032.24080": "Local Climate Adaptive Living Facility – LoCAL",
                    "GCF.family.FP092.17150": "Programme for integrated development and adaptation to climate change in the Niger Basin (PIDACC/NB)",
                    "GCF.family.SAP066.33700": "SCALE – Strengthening Chad’s Adaptation for Land, Ecosystems and smallholders",
                    "GCF.family.FP179.24770": "Tanzania Agriculture Climate Adaptation Technology Deployment Programme (TACATDP)",
                    "GCF.family.FP167.21760": "Transforming Eastern Province through Adaptation",
                    "GCF.family.FP113.16150": "TWENDE: Towards Ending Drought Emergencies: Ecosystem Based Adaptation in Kenya’s Arid and Semi-Arid Rangelands",
                },
                two={
                    "GCF.family.SAP057.30480": "AY4SF - Adolescents and Youth for a Sustainable Future: strengthening climate change adaptation and community resilience through green jobs",
                    "GCF.family.FP127.15510": "Building Climate Resilience of Vulnerable Agricultural Livelihoods in Southern Zimbabwe",
                    "GCF.family.SAP006.19080": "Building resilience of communities living in landscapes threatened under climate change through an ecosystems-based adaptation approach",
                    "GCF.family.FP023.14620": "Climate Resilient Agriculture in three of the Vulnerable Extreme northern crop growing regions (CRAVE)",
                    "GCF.family.SAP011.20560": "Climate-resilient food security for women and men smallholders in Mozambique through integrated risk management",
                    "GCF.family.FP269.29240": "DaIMA – Dairy Interventions for Mitigation and Adaptation",
                    "GCF.family.FP094.15000": "Ensuring climate resilient water supplies in the Comoros Islands",
                    "GCF.family.SAP007.19290": "Integrated Climate Risk Management for Food Security and Livelihoods in Zimbabwe focusing on Masvingo and Rushinga Districts",
                    "GCF.family.FP058.17220": "Responding to the increasing risk of drought: building gender-responsive resilience of the most vulnerable communities",
                    "GCF.family.SAP036.26510": "Sierra Leone Coastal Resilience Project (SLCRP)",
                    "GCF.family.FP041.12870": "Simiyu Climate Resilient Project",
                    "GCF.family.FP026.15240": "Sustainable Landscapes in Eastern Madagascar",
                },
                one={
                    "GCF.family.FP151.24780": "Global Subnational Climate Fund (SnCF Global) – Technical Assistance (TA) Facility",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="adaptation (no filters)",
    inputs=request("adaptation"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.10435.0": "Adaptation Accelerator Program: Building Climate Resilience through Enterprise Acceleration",
                    "AF.family.i00000276.n0000": "Adaptation for Water Access and Resilience in Ewaso Nyiro River Basin",
                    "AF.family.AF00000362.0": "Adaptation Fund Climate Innovation Accelerator II",
                    "AF.family.AF00000215.0": "Adaptation Fund- UN Environment Special Financing Window in Support of Innovation for Adaptation",
                    "GEF.family.2557.0": "Adaptation Learning Mechanism: Learning by Doing",
                    "AF.family.AF00000300.0": "Adaptation to Climate Change and Resilience in the Montenegrin Mountain Areas-Gora",
                    "AF.family.i00000143.n0000": "Armenia National Adaptation Funding Facility",
                    "GEF.family.10934.0": "Building climate resilience in supply chains for the mobilization of adaptation funding",
                    "AF.family.AF00000174.0": "Bunda Climate Resilience and Adaptation Project",
                    "GEF.family.6968.0": "Chad National Adaptation Plan",
                    "GCF.family.SAP038.28350": "Climate Adaptation, Resilience and Engagement in Local Governments (CARE-LG)",
                    "AF.family.i00000234.n0000": "Climate Change Adaptation of Livelihoods through Rural Finance (CALRF)",
                    "AF.family.062MMAAR.0": "Climate changes adaptation project in oasis zones – PACC-ZO",
                    "GEF.family.3227.0": "Conservancy Adaptation Project",
                    "AF.family.031MSCWR.0": "Ecosystem Based Adaptation to Climate Change in Seychelles",
                    "AF.family.i00000279.n0000": "Enhancing Adaptation and Resilience through Nature-based Solutions (EARNSS) in Somalia",
                    "GEF.family.12014.0": "Enhancing Coastal Adaptation and Resilience in Bangladesh (CARB)",
                    "AF.family.i00000315.n0000": "Enhancing resilience to flood and drought through a unique combination of innovative climate adaptation tools, technologies, and practices in Burundi",
                    "GEF.family.2524.0": "Formulation of the National Adaptation Action Plan",
                    "GCF.family.i00000300.n0000": "Guidance on the GCF’s vision, approach and scope for providing support to enhance climate adaptation",
                    "AF.family.i00000194.n0000": "Indigenous Peoples and Local Communities Programme for Locally-led Adaptation",
                    "AF.family.i00000129.n0000": "Mongolia: Sustainable pasture management and adaptation with resilient technologies for herders in Mongolia (SMART-Herders)",
                    "GEF.family.2425.0": "National Adaptation Plan of Action for the Central African Republic",
                    "GEF.family.2156.0": "National Adaptation Program of Action",
                    "GEF.family.2050.0": "National Adaptation Programme of Action",
                    "GEF.family.1970.0": "National Adaptation Programme of Action",
                    "GEF.family.2049.0": "National Adaptation Programme of Action",
                    "GEF.family.2029.0": "National Adaptation Programme of Action (NAPA)",
                    "GEF.family.1960.0": "National Adaptation Programme of Action (NAPA)",
                    "GEF.family.10933.0": "Net-Zero Adaptation Finance (NZAF)",
                    "GEF.family.8020.0": "Planning and Financing Adaptation in Niger",
                    "GEF.family.11566.0": "Programme for innovation in climate adaptation and resilience building solutions (PARS)",
                    "GEF.family.11567.0": "Programme for innovation in climate adaptation and resilience building solutions - Global Coordination",
                    "GEF.family.11711.0": "Promoting climate adaptation and resilience through innovation and entrepreneurship for green jobs in Angola",
                    "GEF.family.11710.0": "Promoting climate adaptation and resilience through innovation and entrepreneurship for green jobs in Madagascar",
                    "GEF.family.4368.0": "Promoting Value Chain Approach to Adaptation in Agriculture",
                    "AF.family.i00000323.n0000": "Restoration of Lake Babati for Enhanced Climate Change Adaptation in Babati District",
                    "AF.family.AF00000270.0": "Rwanda Subnational Adaptation Fund EDA",
                    "AF.family.i00000321.n0000": "Strengthening Local Adaptation Actions for Climate Resilience in Drought-Prone Food Basket Sites of Rwanda",
                    "AF.family.i00000325.n0000": "Strengthening Physical Adaptation and Community Resilience through Tonga's Climate Change Fund",
                    "GEF.family.11849.0": "Systemic Capital for Adaptation Localization and Expansion (SCALE)",
                    "AF.family.059NZAMR.0": "Taking adaptation to the ground: A small Grants Facility for enabling local-level responses to climate change",
                    "AF.family.AF00000355.0": "The Adaptation SMEs Innovation Facility (ASIF)",
                    "GCF.family.FP167.21760": "Transforming Eastern Province through Adaptation",
                    "GCF.family.FP015.14020": "Tuvalu Coastal Adaptation Project (TCAP)",
                },
                two={
                    "AF.family.036MBZCR.0": "Belize Marine Conservation and Climate Adaptation Initiative",
                    "GEF.family.11700.0": "Strengthening Climate Adaptation, Biodiversity Conservation, and Combating Land Degradation through Ecosystem-based Adaptation in Samoa",
                    "GEF.family.11055.0": "Vulnerable Twenty Group funding programme to leverage adaptation by averting and minimizing impacts of climate change",
                },
                one={
                    "AF.family.i00000052.n0000": "Evaluation Policy of the Adaptation Fund",
                    "AF.family.i00000023.n0000": "OPG Annex 4: Gender Policy and Action Plan of the Adaptation Fund",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="extreme weather",
    inputs=request("extreme weather"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.5567.0": "Adapting Community Forestry Landscapes and Associated Community Livelihoods to a Changing Climate, in Particular an Increase in the Frequenc",
                    "GEF.family.10883.0": "Co-management of climate extremes for agriculture resilience via innovative technologies for irrigation in São Tomé and Príncipe",
                    "AF.family.i00000317.n0000": "ECOVERSE - Enhancing Community Resilience to Climate Extremes Across Diverse African Landscapes in Chad and Togo",
                    "AF.family.i00000319.n0000": "Enhancing the Adaptive Capacity and Community Resilience to Climate Extremes and Fragility in Pastoralists and Agro-pastoralists Communities",
                    "GEF.family.4991.0": "Strengthening Climate Information and Early Warning Systems in Tanzania to Support Climate Resilient Development and Adaptation to Climate Change",
                    "GCF.family.FP016.14120": "Strengthening the resilience of smallholder farmers in the Dry Zone to climate variability and extreme events through an integrated approach",
                    "AF.family.AF00000281.0": "Use of Nature-based Solutions to Increase Resilience to Extreme Climate Events in the Atlantic Region of Central America (Belize, Guatemala,",
                },
                two={
                    "GCF.family.FP299.23400": "ADAPT Jamaica: Enhancing climate change resilience of vulnerable smallholders in Central Jamaica",
                    "AF.family.040MMRR.0": "Addressing Climate Change Risks on Water Resources and Food Security in the Dry Zone of Myanmar",
                    "GCF.family.FP012.13440": "Africa Hydromet Program – Strengthening Climate Resilience in Sub-Saharan Africa: Mali Country Project",
                    "GCF.family.SAP041.26460": "ALBAdapt – Climate Services for a Resilient Albania",
                    "GCF.family.FP127.15510": "Building Climate Resilience of Vulnerable Agricultural Livelihoods in Southern Zimbabwe",
                    "GEF.family.4958.0": "Climate Risk Finance for Sustainable and Climate Resilient Rainfed Farming and Pastoral Systems",
                    "GCF.family.FP208.18800": "Enhanced climate resilience in the Trois-Rivières region of Haiti through Integrated Flood Management",
                    "AF.family.AF00000124.0": "Enhancing Adaptive Capacity of Andean Communities through Climate Services (ENANDES) (Chile, Colombia, Peru)",
                    "GCF.family.FP147.20710": "Enhancing Climate Information and Knowledge Services for resilience in 5 island countries of the Pacific Ocean",
                    "GCF.family.SAP018.23430": "Enhancing Climate Information Systems for Resilient Development in Liberia (Liberia CIS)",
                    "GCF.family.FP084.16310": "Enhancing climate resilience of India’s coastal communities",
                    "CIF.family.XPCRTJ037A.0": "Improvement of Weather, Climate, and Hydrological Delivery project",
                    "GCF.family.FP075.17200": "Institutional Development of the State Agency for Hydrometeorology of Tajikistan",
                    "GCF.family.FP037.15400": "Integrated Flood Management to Enhance Climate Resilience of the Vaisigano River Catchment in Samoa",
                    "AF.family.AF00000232.0": "Nature-based Climate Adaptation Programme for the Urban Areas of Penang Island",
                    "GCF.family.FP187.18660": "Ouémé Basin Climate-Resilience Initiative (OCRI) Benin",
                    "GEF.family.8032.0": "Promoting Index-based Weather Insurance for Small Holder Farmers in Burkina Faso",
                    "GCF.family.SAP063.31530": "Scaling up of Caribbean Hydrometeorological and Multi-hazard Early Warning Services (CREWS) in Belize and Trinidad and Tobago",
                    "GCF.family.FP002.13120": "Scaling up the use of Modernized Climate information and Early Warning Systems in Malawi",
                    "GEF.family.5006.0": "Strengthening Climate Information and Early Warning Systems in Africa for Climate Resilient Development and Adaptation to Climate Change",
                    "GEF.family.5003.0": "Strengthening Climate Information and Early Warning Systems in Africa for Climate Resilient Development and Adaptation to Climate Change - B",
                    "GEF.family.4993.0": "Strengthening Climate Information and Early Warning Systems in Africa to Support Climate Resilient Development and Adaptation to Climate Cha",
                    "GEF.family.4994.0": "Strengthening Climate Information and Early Warning Systems in Malawi to Support Climate Resilient Development and Adaptation to Climate Cha",
                    "GEF.family.5004.0": "Strengthening Climate Information and Early Warning Systems in Sao Tome and Principe for Climate Resilient Development and Adaptation to Cli",
                    "GEF.family.5002.0": "Strengthening Climate Information and Early Warning Systems in Western and Central Africa for Climate Resilient Development and Adaptation t",
                },
                one={
                    "GCF.family.FP034.13510": "Building Resilient Communities, Wetland Ecosystems and Associated Catchments in Uganda",
                    "GCF.family.FP023.14620": "Climate Resilient Agriculture in three of the Vulnerable Extreme northern crop growing regions (CRAVE)",
                    "GCF.family.FP238.26620": "Ecosystems-based Adaptation for resilient Watersheds and Communities in Malawi (EbAM)",
                    "AF.family.AF00000340.0": "Implementing Protection Technologies to Foster the Resilience of Aquaculture in the Regions of Huanuco, Junin, and Puno to Strengthen Food S",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="agriculture",
    inputs=request("agriculture"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GCF.family.FP078.16280": "Acumen Resilient Agriculture Fund (ARAF)",
                    "GCF.family.SAP025.22550": "Adaptation of agricultural production systems in Coastal Areas of Northwest Guinea-Bissau",
                    "GEF.family.4453.0": "Adaptation of Small-scale Agriculture (LASAP)",
                    "AF.family.AF00000298.0": "Adaptation of Small-Scale Agriculture for Improved Food Security of Resilient Communities in Papua New Guinea (ASSA)",
                    "GEF.family.5782.0": "Adapting Agriculture to Climate Change in the Gambia",
                    "GCF.family.FP201.19970": "Adapting Philippine Agriculture to Climate Change (APA)",
                    "GCF.family.FP127.15510": "Building Climate Resilience of Vulnerable Agricultural Livelihoods in Southern Zimbabwe",
                    "AF.family.AF00000179.0": "Building resilience for adaptation to climate change and climate vulnernabilities in agriculture in Saint Lucia",
                    "GCF.family.FP270.28620": "Climate Adaptive Irrigation and Sustainable Agriculture for Resilience (CAISAR) in Cambodia",
                    "GEF.family.4366.0": "Climate Resilience Through Conservation Agriculture",
                    "GCF.family.FP246.29230": "Climate Resilient Agriculture in Somalia (Ugbaad)",
                    "GCF.family.FP023.14620": "Climate Resilient Agriculture in three of the Vulnerable Extreme northern crop growing regions (CRAVE)",
                    "CIF.family.XFIPRFF06A.0": "Development of Agroforestry for Sustainable Agriculture",
                    "AF.family.050NARAR.0": "Enhancing the Adaptive Capacity and Increasing Resilience of Small-size Agriculture Producers of the Northeast of Argentina",
                    "GCF.family.FP262.26200": "Green Climate Finance Facility for Fostering Climate-Smart Agriculture in Senegal",
                    "GEF.family.9243.0": "Green-Ag: Transforming Indian Agriculture for Global Environmental Benefits and the Conservation of Critical Biodiversity and Forest Landsca",
                    "GCF.family.FP176.23380": "Hydro-agricultural development with smart agriculture practices resilient to climate change in Niger",
                    "GCF.family.FP048.16250": "Low Emissions and Climate Resilient Agriculture Risk Sharing Facility",
                    "GEF.family.9768.0": "PRC-GEF Partnership Program for Sustainable Agricultural Development",
                    "AF.family.AF00000078.0": "Promoting Climate-Smart Agriculture in West Africa (Benin, Burkina Faso, Ghana, Niger, Togo)",
                    "AF.family.i00000135.n0000": "Resilient Food Systems through Climate Services for Agriculture in Uzbekistan",
                    "AF.family.AF00000117.0": "Scaling up climate-smart agriculture in East Guinea Bissau",
                    "GCF.family.FP219.19810": "Staple Crops Processing Zone (SCPZ): Promoting Sustainable Agricultural Value Chains",
                    "GCF.family.FP072.14990": "Strengthening climate resilience of agricultural livelihoods in Agro-Ecological Regions I and II in Zambia",
                    "GCF.family.FP249.25200": "Strengthening climate Resilience of Vulnerable Agriculture Livelihoods in Iraq (SRVALI)",
                    "GCF.family.FP125.18780": "Strengthening the resilience of smallholder agriculture to climate change-induced water insecurity in the Central Highlands and South-Centra",
                    "GCF.family.FP107.16570": "Supporting Climate Resilience and Transformational Change in the Agriculture Sector in Bhutan",
                    "GEF.family.4583.0": "Sustainable Land Management and Climate-Friendly Agriculture",
                    "GEF.family.11918.0": "Sustainable Transformation of Agriculture in Uruguay",
                    "GCF.family.FP179.24770": "Tanzania Agriculture Climate Adaptation Technology Deployment Programme (TACATDP)",
                    "GEF.family.11824.0": "Transformation of Agrifood Systems through Smart Agriculture in Samoa",
                    "GEF.family.11368.0": "Transforming Nauru’s Food Systems through Climate Smart Agriculture",
                    "GCF.family.SAP043.20500": 'Upscaling "Naatangue" integrated family and village farms for a resilient agriculture in Senegal',
                },
                two={
                    "GEF.family.10497.0": "AGRI3 A Forest Conservation and Sustainable Agriculture Fund for Developing Countries",
                    "GCF.family.SAP005.19070": "Enhanced climate resilience of rural communities in central and north Benin through the implementation of ecosystem-based adaptation (EbA) i",
                    "GCF.family.FP170.15500": "Enhancing climate resilience in Thailand through effective water management and sustainable agriculture",
                    "GCF.family.FP114.16490": "Program on Affirmative Finance Action for Women in Africa (AFAWA): Financing Climate Resilient Agricultural Practices in Ghana",
                    "GCF.family.FP199.23210": "Public-Social-Private Partnerships for Ecologically-Sound Agriculture and Resilient Livelihood in Northern Tonle Sap Basin (PEARL)",
                    "GCF.family.FP108.19180": "Transforming the Indus Basin with Climate Resilient Agriculture and Water Management",
                    "GCF.family.FP119.18030": "Water Banking and Adaptation of Agriculture to Climate Change in Northern Gaza",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="private sector",
    inputs=request("private sector"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GCF.family.i00000285.n0000": "Private Sector Strategy",
                    "GEF.family.10974.0": "A private investment facility for nature-based coastal climate resilience in the Least Developed Countries (LDCs)",
                    "GEF.family.4929.0": "AfDB-PPP Public-Private Partnership Program",
                    "GCF.family.FP242.27550": "Caribbean Net-Zero and Resilient Private Sector",
                    "GCF.family.SAP047.29290": "Climaventures: Harnessing the Domestic Private Sector Ecosystem for Climate Action in Pakistan",
                    "GCF.family.FP181.24530": "CRAFT - Catalytic Capital for First Private Investment Fund for Adaptation Technologies in Developing Countries",
                    "CIF.family.XPCRZM074A.0": "Private Sector Support to Climate Resilience in Zambia",
                    "GEF.family.9941.0": "Structuring and Launching CRAFT: the First Private Sector Climate Resilience & Adaptation Fund for Developing Countries",
                    "GCF.family.i00000267.n0000": "Terms of reference for the Private Sector Advisory Group",
                },
                two={
                    "GEF.family.4599.0": "Building Adaptive Capacity to Catalyze Active Public and Private Sector Participation to Manage the Exposure and Sensitivity of Water Supply",
                    "GCF.family.FP190.25730": "Climate Investor Two",
                    "GCF.family.FP098.17840": "DBSA Climate Finance Facility",
                    "GEF.family.4840.0": "Energy Efficient Production and Utilization of Charcoal through Innovative Technologies and Private Sector Involvement",
                    "CIF.family.XFIPBR012A.0": "Forest Information to Support Public and Private Sectors in Management Initiatives",
                    "GCF.family.FP205.26840": "Infrastructure Climate Resilient Fund (ICRF)",
                    "GCF.family.FP061.15200": "Integrated physical adaptation and community resilience through an enhanced direct access pilot in the public, private, and civil society se",
                    "GCF.family.FP235.28750": "Mangroves for climate: Public, Private and Community Partnerships for Mitigation and Adaptation in Ecuador",
                    "CIF.family.XSRENP504A.0": "Nepal Private Sector – Led Mini-Grid Energy Access Project",
                    "GEF.family.11064.0": "Private Sector Energy Efficiency Programme Phase 2 (PSEEP2)",
                    "GEF.family.967.0": "Private Sector Led Development of On-Grid Wind Power in Tunisia",
                    "CIF.family.XCTFTR077A.0": "Private Sector Renewable Energy and Energy Efficiency Project",
                    "GEF.family.11569.0": "Promoting climate change adaptation and resilience through innovation and entrepreneurship for green jobs in Malawi",
                    "GCF.family.FP150.20540": "Promoting private sector investment through large scale adoption of energy saving technologies and equipment for Textile and Readymade Garme",
                    "GCF.family.FP063.12780": "Promoting private sector investments in energy efficiency in the industrial sector and in Paraguay",
                    "GEF.family.11829.0": "Promoting transition to electric mobility for low carbon development in the Kyrgyz Republic: Enhancing charging infrastructure and catalysin",
                    "GCF.family.FP199.23210": "Public-Social-Private Partnerships for Ecologically-Sound Agriculture and Resilient Livelihood in Northern Tonle Sap Basin (PEARL)",
                    "GEF.family.1686.0": "Renewable Energy Project",
                },
                one={
                    "GCF.family.FP195.26240": "E-Motion: E-Mobility and Low Carbon Transportation",
                    "GCF.family.FP081.18790": "Line of Credit for Solar rooftop segment for commercial, industrial and residential housing sectors",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="loss and damage",
    inputs=request(
        query="loss and damage",
        published=published_between(date(2015, 1, 1), date(2026, 12, 31)),
    ),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "GEF.family.11055.0": "Vulnerable Twenty Group funding programme to leverage adaptation by averting and minimizing impacts of climate change",
                },
                two={
                    "GEF.family.11008.0": "African Climate Risk Insurance Facility-Derisking Adaptation to Climate Change in Africa",
                    "GCF.family.FP281.29710": "Direct Financing for Communities and Businesses to Respond to Climate Change in the Cook Islands",
                    "GCF.family.FP013.13490": "Improving the resilience of vulnerable coastal communities to climate change related impacts in Viet Nam",
                    "GCF.family.FP258.29450": "Multi-country Project Advancing Early Warnings for All (EW4All)",
                    "GCF.family.FP109.17260": "Safeguarding rural communities and their physical and economic assets from climate induced disasters in Timor-Leste",
                    "GCF.family.FP216.22150": "Scaling up climate resilient flood risk management in Bosnia and Herzegovina",
                    "GEF.family.6915.0": "Southeast Europe and Central Asia Catastrophe Risk Insurance Facility",
                    "AF.family.i00000141.n0000": "Strengthening the Adaptive Capacity of Coastal Communities of Cuba and Panama to Climate Change through the Binational Exchange of Best Prac",
                },
                one={
                    "GCF.family.SAP062.20230": "Dominica Community Resilience Enhancement Project (DOMCREP)",
                    "GCF.family.FP208.18800": "Enhanced climate resilience in the Trois-Rivières region of Haiti through Integrated Flood Management",
                    "GCF.family.FP147.20710": "Enhancing Climate Information and Knowledge Services for resilience in 5 island countries of the Pacific Ocean",
                    "GCF.family.FP171.22700": "Enhancing Early Warning Systems to build greater resilience to hydro-meteorological hazards in Timor-Leste",
                    "GCF.family.FP176.23380": "Hydro-agricultural development with smart agriculture practices resilient to climate change in Niger",
                    "AF.family.AF00000324.0": "Innovative Adaptation Financing to Build the Resilience and Adaptive Capacity of Smallholder Farmers in Bhutan (InAF-Bhutan)",
                    "GCF.family.FP037.15400": "Integrated Flood Management to Enhance Climate Resilience of the Vaisigano River Catchment in Samoa",
                    "AF.family.AF00000122.0": "Integrating Flood and Drought Management and Early Warning for Climate Change Adaptation in the Volta Basin (Benin, Burkina Faso, Côte d’Ivo",
                    "GEF.family.10431.0": "Partnerships for Coral Reef Finance and Insurance in Asia and the Pacific",
                    "GEF.family.8032.0": "Promoting Index-based Weather Insurance for Small Holder Farmers in Burkina Faso",
                    "GCF.family.FP222.28450": "Renewable Energy Performance Platform (REPP 2)",
                    "GCF.family.FP133.17880": "Resilience to hurricanes in the building sector in Antigua and Barbuda",
                    "GCF.family.FP002.13120": "Scaling up the use of Modernized Climate information and Early Warning Systems in Malawi",
                    "GCF.family.FP018.13290": "Scaling-up of Glacial Lake Outburst Flood (GLOF) risk reduction in Northern Pakistan",
                    "GCF.family.SAP069.30860": "Strengthening Community Resilience to the Adverse Effects of Climate Change with an Emphasis on Food Security and Gender Considerations in Priority Areas of…",
                    "GCF.family.FP107.16570": "Supporting Climate Resilience and Transformational Change in the Agriculture Sector in Bhutan",
                },
            ),
        ),
    ],
)
