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
            published, *label_filters("category::Litigation"), *label_filters(*labels)
        ),
        page_size=20,
        msm=MSM,
    )


dataset = Dataset[DocumentsRequest, SearchResponse[SearchResult], dict[str, str]](
    name="documents_ccc",
    cases=[],
)

dataset.add_case(
    name="juliana (no filters)",
    inputs=request("juliana"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.14255.0": "Juliana v. United States",
                    "Sabin.family.8353.0": "Juliana v. United States",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.88891.0": "Juliana v. United States",
                },
                two={
                    "Sabin.family.83933.0": "In re Juliana",
                    "Sabin.family.8004.0": "In re United States",
                    "Sabin.family.8001.0": "In re United States",
                    "Sabin.family.130610.0": "Juliana Youth v. United States of America (Jóvenes ex Juliana v. Estados Unidos de América)",
                    "Sabin.family.5335.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.8186.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.7870.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.43062.0": "United States v. U.S. District Court for the District of Oregon",
                    "Sabin.family.7087.0": "United States v. U.S. District Court for the District of Oregon",
                    "Sabin.family.7290.0": "United States v. U.S. District Court for the District of Oregon",
                    "Sabin.family.7298.0": "United States v. U.S. District Court for the District of Oregon",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="milieudefensie",
    inputs=request("milieudefensie"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.133068.0": "Milieudefensie et al. v. Shell plc (No New Oil and Gas Fields Case)",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                },
                two={
                    "Sabin.family.11365.0": "BankTrack, et al. vs. ING Bank",
                },
                one={
                    "Sabin.family.135078.0": "Client Earth Complaint Concerning Open AI",
                    "Sabin.family.13009.0": "ClientEarth v. European Investment Bank",
                    "Sabin.family.18696.0": "ClientEarth v. Shell’s Board of Directors",
                    "Sabin.family.89638.0": "Complaint over Shell’s net zero by 2050 claims",
                    "Sabin.family.17244.0": "FossielVrij NL v. KLM",
                    "Sabin.family.12902.0": "Friends of the Earth v. UK Export Finance",
                    "Sabin.family.19287.0": "Greenpeace Italy et al. v. ENI S.p.A., the Italian Ministry of Economy and Finance and Cassa Depositi e Prestiti S.p.A.",
                    "Sabin.family.67807.0": "Greenpeace Netherlands and 8 citizens of Bonaire v. The Netherlands",
                    "Sabin.family.13004.0": "Greenpeace Netherlands v. State of the Netherlands",
                    "Sabin.family.15547.0": "Greenpeace Nordic and Others v. Norway",
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.72178.0": "Indigenous leaders of AIDESEP and FECONAU et al. vs. Louis Dreyfus Company B.V",
                    "Sabin.family.109700.0": "Lighthiser v. Trump",
                    "Sabin.family.11361.0": "Market Forces v. SMBC, MUFG and Mizuho",
                    "Sabin.family.9313.0": "Notre Affaire à Tous et al. v. TotalEnergies SE",
                    "Sabin.family.18777.0": "Notre Affaire à Tous Les Amis de la Terre, and Oxfam France v. BNP Paribas",
                    "Sabin.family.14765.0": "Pabai Pabai and Guy Paul Kabai v. Commonwealth of Australia",
                    "Sabin.family.15115.0": "R (Finch on behalf of the Weald Action Group & Others) v. Surrey County Council (& Others)",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.10954.0": "Smith v. Fonterra Co-Operative Group Limited",
                    "Sabin.family.127121.0": "Suncor Energy (U.S.A.) Inc. v. County Commissioners of Boulder County",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                    "Sabin.family.72181.0": "VU Climate Change and Sustainability Law Clinic et al. vs. One-Dyas",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="1:25-cv-02214",
    inputs=request("1:25-cv-02214"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.130975.0": "Save Long Beach Island, Inc. v. U.S. Department of Commerce",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="13-1820",
    inputs=request("13-1820"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.1221.0": "Chesapeake Climate Action Network v. Export-Import Bank of the United States",
                },
                two={
                    "Sabin.family.1219.0": "Chesapeake Climate Action Network v. Export-Import Bank of the United States",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="24-3397",
    inputs=request("24-3397"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.69198.0": "Center for Biological Diversity v. Burgum",
                },
                one={
                    "Sabin.family.12471.0": "Center for Biological Diversity v. Federal Energy Regulatory Commission",
                    "Sabin.family.20387.0": "Center for Biological Diversity v. U.S. Department of Energy",
                    "Sabin.family.98918.0": "Sierra Club v. U.S. Department of Energy",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="air pollution",
    inputs=request("air pollution"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.21046.0": "Center for Biological Diversity v. Regan",
                    "Sabin.family.135138.0": "ClientEarth v. Poland (on behalf of a resident of Rybnik)",
                    "Sabin.family.131694.0": "Friends of the Earth and Others v. France",
                    "Sabin.family.98785.0": "Greenpeace Mexico v. Secretary of the Environment of the Government of the State of Mexico",
                    "Sabin.family.21391.0": "Health and Sustainability Institute v. the Federal Union and others (Emission of pollutants by motor vehicles)",
                    "Sabin.family.6219.0": "Humane Society of United States v. Pruitt",
                    "Sabin.family.133618.0": "Kentucky v. EPA",
                    "Sabin.family.13303.0": "New York v. EPA",
                    "Sabin.family.21400.0": "Prosecutor’s Office of the State of Goiás v. State of Goiás (State public policy on air quality control)",
                    "Sabin.family.13017.0": "Segovia et al. v. Climate Change Commission",
                },
                two={
                    "Sabin.family.91945.0": "Advocates for a Cleaner Tacoma v. Puget Sound Clean Air Agency",
                    "Sabin.family.13345.0": "American Lung Association v. EPA",
                    "Sabin.family.13093.0": "American Public Health Association v. EPA",
                    "Sabin.family.14405.0": "California Trucking Association v. South Coast Air Quality Management District",
                    "Sabin.family.13090.0": "California v. EPA",
                    "Sabin.family.10465.0": "Citizens’ Committee on the Kobe Coal-Fired Power Plant v. Kobe Steel Ltd., et al.",
                    "Sabin.family.130631.0": "Environment Victoria Inc v AGL Loy Yang Pty Ltd",
                    "Sabin.family.134089.0": "Haroon Farooq v. Government of Punjab",
                    "Sabin.family.782.0": "Humane Society of the United States v. McCarthy",
                    "Sabin.family.12668.0": "Western States Petroleum Association v. California Air Resources Board",
                },
                one={
                    "Sabin.family.69296.0": "Air Alliance Houston v. EPA",
                    "Sabin.family.7998.0": "Appalachian Voices v. State Air Pollution Control Board",
                    "Sabin.family.7996.0": "Appalachian Voices v. State Air Pollution Control Board",
                    "Sabin.family.133160.0": "Mr. A v. Minister of the Interior",
                    "Sabin.family.3019.0": "Virginia Chapter of the Sierra Club v. Virginia State Air Pollution Control Board",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="juliana (USA)",
    inputs=request(
        query="juliana",
        labels=["country::USA"],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.14255.0": "Juliana v. United States",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.8353.0": "Juliana v. United States",
                    "Sabin.family.88891.0": "Juliana v. United States",
                },
                two={
                    "Sabin.family.83933.0": "In re Juliana",
                    "Sabin.family.8004.0": "In re United States",
                    "Sabin.family.8001.0": "In re United States",
                    "Sabin.family.5335.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.8186.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.7870.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.7087.0": "United States v. U.S. District Court for the District of Oregon",
                    "Sabin.family.7298.0": "United States v. U.S. District Court for the District of Oregon",
                    "Sabin.family.7290.0": "United States v. U.S. District Court for the District of Oregon",
                    "Sabin.family.43062.0": "United States v. U.S. District Court for the District of Oregon",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="juliana v. united states",
    inputs=request(
        query="juliana v. united states",
        labels=["country::USA"],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.14255.0": "Juliana v. United States",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.8353.0": "Juliana v. United States",
                    "Sabin.family.88891.0": "Juliana v. United States",
                },
                two={
                    "Sabin.family.83933.0": "In re Juliana",
                    "Sabin.family.8004.0": "In re United States",
                    "Sabin.family.8001.0": "In re United States",
                    "Sabin.family.5335.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.8186.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.7870.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.7087.0": "United States v. U.S. District Court for the District of Oregon",
                    "Sabin.family.7298.0": "United States v. U.S. District Court for the District of Oregon",
                    "Sabin.family.7290.0": "United States v. U.S. District Court for the District of Oregon",
                    "Sabin.family.43062.0": "United States v. U.S. District Court for the District of Oregon",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="pabai",
    inputs=request(
        query="pabai",
        labels=["country::AUS"],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.14765.0": "Pabai Pabai and Guy Paul Kabai v. Commonwealth of Australia",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="la rose (CAN)",
    inputs=request(
        query="la rose",
        labels=["country::CAN"],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.9909.0": "La Rose v. His Majesty the King",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="sharma",
    inputs=request(
        query="sharma",
        labels=["country::AUS"],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.12132.0": "Sharma and others v. Minister for the Environment",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="urgenda",
    inputs=request("urgenda"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.2823.0": "Urgenda Foundation v. State of the Netherlands",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="klimaseniorinnen",
    inputs=request("klimaseniorinnen"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                },
                two={
                    "Sabin.family.3585.0": "Association of Swiss Senior Women for Climate Protection v. Federal Department of the Environment Transport, Energy and Communications (DETE",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="neubauer",
    inputs=request("neubauer"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.11817.0": "Neubauer, et al. v. Germany",
                },
                one={
                    "Sabin.family.18244.0": "Engels and Others v. Germany",
                    "Sabin.family.131430.0": "Greenpeace e.V. and Germanwatch e.V. v. Germany (Challenge on amended Federal Climate Protection Act)",
                    "Sabin.family.14612.0": "Leonie Frank, et. al v. State of Saarland",
                    "Sabin.family.54999.0": "Steinmetz, et al. v. Germany II",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="lliuya",
    inputs=request("lliuya"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.3648.0": "Luciano Lliuya v. RWE AG",
                },
                one={
                    "Sabin.family.131898.0": "Pakistan Climate Cost Case",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="denman",
    inputs=request("denman"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.130612.0": "MACH Energy Australia Pty Ltd v. Denman Aberdeen Muswellbrook Scone Healthy Environment Group Inc",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="asmania",
    inputs=request("asmania"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.17478.0": "Asmania et al. vs Holcim",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="bonaire",
    inputs=request("bonaire"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.67807.0": "Greenpeace Netherlands and 8 citizens of Bonaire v. The Netherlands",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="la rose (no filters)",
    inputs=request("la rose"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.9909.0": "La Rose v. His Majesty the King",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="honolulu",
    inputs=request("honolulu"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.127112.0": "City & County of Honolulu v. Chevron Corp.",
                    "Sabin.family.18991.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.11077.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.42800.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.18577.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.12081.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.13186.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.54799.0": "Shell plc v. City & County of Honolulu",
                    "Sabin.family.18319.0": "Sunoco LP v. City & County of Honolulu",
                    "Sabin.family.43692.0": "Sunoco LP v. City & County of Honolulu",
                },
                one={
                    "Sabin.family.17724.0": "Aloha Petroleum Ltd. v. National Union Fire Insurance Co. of Pittsburgh",
                    "Sabin.family.13237.0": "County of Maui v. Chevron USA Inc.",
                    "Sabin.family.12622.0": "County of Maui v. Sunoco LP",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="milieudefensie v. shell",
    inputs=request("milieudefensie v. shell"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                },
                two={
                    "Sabin.family.133068.0": "Milieudefensie et al. v. Shell plc (No New Oil and Gas Fields Case)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="odette",
    inputs=request("odette"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.131983.0": "Casquejo and others v Shell plc and another (the Odette Case)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="finch",
    inputs=request(
        query="finch",
        labels=["jurisdiction::United Kingdom"],
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.15115.0": "R (Finch on behalf of the Weald Action Group & Others) v. Surrey County Council (& Others)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="miko",
    inputs=request("miko"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.19289.0": "Alcantara S.p.A. v. Miko S.r.l.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="abe lim & others v minister of natural resources and environmental sustainability and government of malaysia",
    inputs=request(
        "abe lim & others v minister of natural resources and environmental sustainability and government of malaysia"
    ),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.133063.0": "Abe Lim & Others v Minister of Natural Resources and Environmental Sustainability and Government of Malaysia",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="china",
    inputs=request(
        query="china",
        labels=["country::CHN"],
    ),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.77614.0": "Beijing Grassland Alliance Environmental Protection Center v. Xingyi Shangcheng Power Generation Company Limited",
                    "Sabin.family.17525.0": "The Friends of Nature Institute v. Gansu State Grid",
                    "Sabin.family.19708.0": "The Friends of Nature Institute v. Ningxia State Grid",
                },
                two={
                    "Sabin.family.18746.0": "Beijing Fengfujiuxin Marketing and Technology Co. Ltd. v Zhongyan Zhichuang Blockchain Co. Ltd.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="advisory opinion",
    inputs=request("advisory opinion"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.6520.0": "A Request for an Advisory Opinion from the Inter-American Court of Human Rights Concerning the Interpretation of Article 1(1), 4(1) and 5(1)",
                    "Sabin.family.5041.0": "Advisory Opinion No. 016-13-DTI-CC",
                    "Sabin.family.103955.0": "Föreningen Greenpeace Norden and Natur og Ungdom v. State of Norway (EFTA Court Advisory Opinion)",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.18416.0": "Request for an Advisory Opinion submitted by the Commission of Small Island States on Climate Change and International Law",
                },
                two={
                    "Sabin.family.2746.0": "Opinion of Advocate General Sharpston (On request for preliminary ruling from Gerechtshof ’s-Hertogenbosch (Netherlands))",
                },
                one={
                    "Sabin.family.42567.0": "Greenpeace Nordic and Nature & Youth v. Energy Ministry (The North Sea Fields Case)",
                    "Sabin.family.19555.0": "Opinion of the National Human Rights Commission on the climate crisis and human rights",
                    "Sabin.family.19961.0": "Opinion of the National Human Rights Commission on the Constitutional Complaints on Constitutionality of Carbon Neutrality Act",
                    "Sabin.family.133579.0": "Reference Re Clean Electricity Regulations",
                    "Sabin.family.9077.0": "Saskatchewan et al. v. Canada re Greenhouse Gas Pollution Pricing Act",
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
                    "Sabin.family.16973.0": "Gaurav Bansal v. Union of India",
                    "Sabin.family.131422.0": "In Re: In the matter of “Beat the Heatwave and Climatic Change to Save the Life of Public at Large”",
                    "Sabin.family.67806.0": "MK Ranjitsinh et al. v. Union of India et al. (Modification of April 2021 Judgment)",
                    "Sabin.family.4972.0": "Ridhima Pandey v. Union of India",
                },
                two={
                    "Sabin.family.22625.0": "Ashish Kumar Garg v. State of Uttarakhand",
                    "Sabin.family.13379.0": "Association for Protection of Democratic Rights v. The State of West Bengal and Others",
                    "Sabin.family.132622.0": "Conservation of Endangered Species M.K. Ranjitsinh v Union of India (Objections to the Committee Reports)",
                    "Sabin.family.13170.0": "Hanuman Laxman Aroskar v. Union of India",
                    "Sabin.family.17013.0": "Hindustan Zinc Ltd. v. Rajasthan Electricity Regulatory Commission",
                    "Sabin.family.11052.0": "In re Court on its own motion v. State of Himachal Pradesh and others",
                    "Sabin.family.16975.0": "Indian Council for Enviro-Legal Action (ICELA) v. MoEF",
                    "Sabin.family.17011.0": "Mahendra Pandey v. Union of India",
                    "Sabin.family.17016.0": "Rajiv Dutta v. Union of India",
                    "Sabin.family.17018.0": "Society for Protection of Environment & Biodiversity v. Union of India",
                    "Sabin.family.17021.0": "Sukhdev Vihar Welfare Residents Association v. Union of India",
                    "Sabin.family.90098.0": "Vivek Kumar Sharma vs The State Of Madhya Pradesh",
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
                    "Sabin.family.20335.0": "ADO 54 (Amazon Deforestation)",
                    "Sabin.family.14957.0": "Laboratório do Observatório do Clima v. Minister of Environment and Brazil",
                    "Sabin.family.11669.0": "PSB et al. v. Brazil (on Amazon Fund)",
                    "Sabin.family.11672.0": "PSB et al. v. Brazil (on Climate Fund)",
                    "Sabin.family.12697.0": "PSB et al. v. Brazil (on deforestation and human rights)",
                },
                two={
                    "Sabin.family.17130.0": "ADI 6932 (Eletrobras Privatization)",
                    "Sabin.family.17671.0": "ADI 7095 (Complexo Termelétrico Jorge Lacerda)",
                    "Sabin.family.134146.0": "ADI 7467 (Atmospheric Emissions from Offshore Platforms)",
                    "Sabin.family.77928.0": "ADI 7582 (Indigenous Genocide Law)",
                    "Sabin.family.77930.0": "ADI 7596 (RenovaBio and Unlawful Interference in Economic Activity)",
                    "Sabin.family.84436.0": "ADI 7617 (RenovaBio)",
                    "Sabin.family.132128.0": "ADI 7775 (Law Against the Soy Moratorium in Rondônia)",
                    "Sabin.family.131383.0": "ADPF 1215 (Paving of BR-319)",
                    "Sabin.family.134158.0": "ADPF 743 (Fires in the Pantanal and Amazon)",
                    "Sabin.family.17092.0": "ADPF 746 (Fires in the Pantanal and the Amazon Forest)",
                    "Sabin.family.20339.0": "ADPF 755 (Federal environmental sanctioning process)",
                    "Sabin.family.20342.0": "ADPF 857 (Pantanal Wildfires)",
                    "Sabin.family.126715.0": "Aerial Spraying of Pesticides and Normative Omission",
                    "Sabin.family.109761.0": "Brazilian Emissions Trading System and Insurers",
                    "Sabin.family.133354.0": "Climate Observatory vs. DNIT",
                    "Sabin.family.17103.0": "Conectas Direitos Humanos v. BNDES and BNDESPAR",
                    "Sabin.family.131851.0": "Federal Prosecution Service (MPF) v. Eclair Diavan",
                    "Sabin.family.19738.0": "Federal Public Prosecutor’s Office (MPF) v. Brazil and others (Sea advance and coastal erosion)",
                    "Sabin.family.133360.0": "Federal Public Prosecutor’s Office vs. Volkswagen do Brasil Indústria Ltda",
                    "Sabin.family.75369.0": "IBAMA v. Municipality of Pitimbu and others",
                    "Sabin.family.21174.0": "IBAMA vs. Brandão e Jovino",
                    "Sabin.family.21176.0": "IBAMA vs. Minerva Ribeiro de Barros e Genesisagro S/A",
                    "Sabin.family.12742.0": "Institute of Amazonian Studies v. Brazil",
                    "Sabin.family.18582.0": "Instituto Internacional Arayara vs. National Electrical Energy Agency and Brazil",
                    "Sabin.family.17057.0": "ISA, ABRAMPA and Greenpeace v. Brazil",
                    "Sabin.family.134374.0": "Ministério Público Federal and Instituto Preservar v. Shell Brasil Petróleo Ltda.",
                    "Sabin.family.13997.0": "Ministério Público Federal v. de Rezende",
                    "Sabin.family.14471.0": "Ministério Público Federal v. IBAMA",
                    "Sabin.family.134144.0": "Ministério Público Federal vs. Estado do Amazonas (Legal Reserve in the Amazon)",
                    "Sabin.family.133943.0": "MPF and MPSP vs. Petrobras and IBAMA (Stage 4 of the Pre-Salt)",
                    "Sabin.family.132120.0": "Observatório do Clima e outros vs. IBAMA, Petrobras e União Federal (Revocation of the Operating License for drilling at the mouth of the Am",
                    "Sabin.family.21842.0": "Public Defender’s Office of the State of Pará vs. Brazil AGFOR LLC and others (Project 2252 carbon credits and “forest carbon grabbing”)",
                    "Sabin.family.21840.0": "Public Defender’s Office of the State of Pará vs. RMDLT Property Group and others (Project 997 carbon credits and “forest carbon grabbing”)",
                    "Sabin.family.13429.0": "Six Youths v. Minister of Environment and Others",
                },
                one={
                    "Sabin.family.72176.0": "ClientEarth vs. Cargill",
                    "Sabin.family.69188.0": "Zero Carbon Holdings, LLC v. Aspiration Partners, Inc.",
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
                    "Sabin.family.8061.0": "Family Farmers and Greenpeace Germany v. Germany",
                    "Sabin.family.131430.0": "Greenpeace e.V. and Germanwatch e.V. v. Germany (Challenge on amended Federal Climate Protection Act)",
                    "Sabin.family.3648.0": "Luciano Lliuya v. RWE AG",
                    "Sabin.family.11817.0": "Neubauer, et al. v. Germany",
                },
                two={
                    "Sabin.family.2770.0": "(B.U.N.D.) e.V. v. Minister for Commerce and Labor on behalf of Federal Republic of Germany",
                    "Sabin.family.14602.0": "Alena Hochstadt, et al. v. State of Hessen",
                    "Sabin.family.14659.0": "Barbara Metz et al., v. Wintershall Dea AG",
                    "Sabin.family.135040.0": "BUND et al. v. Germany (Fossil Fuels, CCS and Gas Power Plants)",
                    "Sabin.family.17805.0": "Deutsche Umwelthilfe (DUH) v. Germany",
                    "Sabin.family.19171.0": "Deutsche Umwelthilfe v. Germany (LULUCF)",
                    "Sabin.family.19185.0": "DUH and BUND v. Germany",
                    "Sabin.family.133074.0": "DUH v. Federal Republic of Germany (Climate Protection Programme 2026)",
                    "Sabin.family.134403.0": "DUH v. Germany (Building Modernization Act)",
                    "Sabin.family.133899.0": "DUH/NABU v. Germany (Lawsuits against Binz LNG pipeline (Rügen))",
                    "Sabin.family.18244.0": "Engels and Others v. Germany",
                    "Sabin.family.133282.0": "Federation of German Consumer Organisations v. FIFA",
                    "Sabin.family.135047.0": "Federation of German Consumer Organizations (vzbv) v. Google Ireland Limited (Google Flights Emission Figures)",
                    "Sabin.family.135050.0": "Federation of German Consumer Organizations (vzbv) v. Yippie GmbH (100% Climate-Neutral Gas)",
                    "Sabin.family.2737.0": "Flachglas Torgau GmbH v. Federal Republic of Germany",
                    "Sabin.family.109891.0": "Germanwatch v. Germany",
                    "Sabin.family.131432.0": "Greenpeace e.V. and Germanwatch e.V. v. Germany (Failure to adopt effective climate measures in transport sector)",
                    "Sabin.family.19159.0": "Individuals v. Germany",
                    "Sabin.family.16019.0": "Kaiser, et al. v. Volkswagen AG",
                    "Sabin.family.2772.0": "Miersch/Maxeiner v. Germany",
                    "Sabin.family.16018.0": "Steinmetz, et al. v. Germany",
                    "Sabin.family.54999.0": "Steinmetz, et al. v. Germany II",
                    "Sabin.family.77617.0": "Steinmetz, et al. v. Germany III",
                    "Sabin.family.13733.0": "Strabag and others v. Germany",
                    "Sabin.family.14614.0": "Tristan Runge, et al. v. State of Saxony",
                },
                one={
                    "Sabin.family.9841.0": "Bitter v. Germany",
                    "Sabin.family.18404.0": "Deutsche Umwelthilfe v. Germany",
                    "Sabin.family.10986.0": "Evonik Degussa GmbH v Republic of Germany",
                    "Sabin.family.9443.0": "ExxonMobil v. Germany",
                    "Sabin.family.2708.0": "Germany v. Nordzucker AG",
                    "Sabin.family.10975.0": "INEOS Köln GmbH v Republic of Germany",
                    "Sabin.family.10968.0": "Trinseo v. Federal Republic of Germany",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="south korea",
    inputs=request("south korea"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.54792.0": "Byung-In Kim et al. v. South Korea",
                    "Sabin.family.10960.0": "Do-Hyun Kim et al. v. South Korea",
                    "Sabin.family.54797.0": "Min-A Park v. South Korea",
                    "Sabin.family.54795.0": "Woodpecker et al. v. South Korea",
                },
                two={
                    "Sabin.family.134196.0": "In re Samcheok Blue Power Corporate Bond Credit Rating",
                    "Sabin.family.130596.0": "Kang et al. v. KEXIM and KSURE",
                    "Sabin.family.16485.0": "Kang et al. v. KSURE and KEXIM",
                    "Sabin.family.134193.0": "KFTC Review Request on Unfair Terms in Personal Auto Insurance Policies",
                    "Sabin.family.130588.0": "Kim et al. v. KOGAS",
                    "Sabin.family.130598.0": "Kim et al. v. Minister of Land, Infrastructure and Transport",
                    "Sabin.family.130600.0": "Kim et al. v. POSCO",
                    "Sabin.family.84287.0": "Kim Min et al. v. Kim Tae-Hyun et al.",
                    "Sabin.family.12363.0": "Korean Biomass Plaintiffs v. South Korea",
                    "Sabin.family.130802.0": "Ma et al. v. KEPCO et. al",
                    "Sabin.family.134713.0": "OECD NCP Complaint Concerning Korean Financial Institutions’ Financing of LNG Carriers",
                    "Sabin.family.19555.0": "Opinion of the National Human Rights Commission on the climate crisis and human rights",
                    "Sabin.family.19961.0": "Opinion of the National Human Rights Commission on the Constitutional Complaints on Constitutionality of Carbon Neutrality Act",
                    "Sabin.family.134190.0": "Public Interest Audit Request on NPS’s Coal Exclusion Policy",
                    "Sabin.family.84283.0": "Senior Citizens v. Korea",
                    "Sabin.family.19786.0": "SFOC et al. v. Minister of Health and Welfare",
                    "Sabin.family.19557.0": "Yeon-Tae Kim et al. v. Minister of Land, Infrastructure and Transport",
                },
                one={
                    "Sabin.family.42863.0": "Hyundai Steel Co. v. United States",
                    "Sabin.family.132240.0": "Regulatory complaint to the Singapore Exchange regarding Korea Electric Power Corporation (KEPCO)’s US$11 billion bond issuance",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="argentina",
    inputs=request("argentina"),
    metadata={"intent": "collect_set"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.11820.0": "Asociación Civil por la Justicia Ambiental v. Province of Entre Ríos, et al. (Delta del Paraná case)",
                    "Sabin.family.19974.0": "FARN v. Ministry of the Environment and Sustainable Development",
                    "Sabin.family.134202.0": "Greenpeace Argentina et al. v. Argentina",
                    "Sabin.family.15272.0": "Greenpeace Argentina et. al., v. Argentina et. al.",
                },
                two={
                    "Sabin.family.134205.0": "Argentine Association of Jurists et al v. Argentina et al",
                    "Sabin.family.19976.0": "Bartoli, Jorge et al v. Santa Fe Province",
                    "Sabin.family.12217.0": "Carballo et al. v. MSU S.A., UGEN S.A., & General Electric",
                    "Sabin.family.12219.0": "Carballo, et al. v. State of the Province of Buenos Aires and the Provincial Agency for Sustainable Development",
                    "Sabin.family.134207.0": "Centro de Ex Combatientes Islas Malvinas La Plata (CECIM) et al. v. Rockhopper Exploration PLC et al.",
                    "Sabin.family.19980.0": "Comunidad aborigen de Santuario de Tres Pozos et al v. Jujuy Province",
                    "Sabin.family.12209.0": "FOMEA v. MSU S.A., Rio Energy S.A., & General Electric",
                    "Sabin.family.134649.0": "Foundation for the Development of Sustainable Policies v. Government of the Province of Córdoba et al. (Lago San Roque Case)",
                    "Sabin.family.15270.0": "Guillermo Tristan Montenegro v. Ministry of Environment and Sustainable Development",
                    "Sabin.family.12211.0": "Hahn et al. v. APR Energy S.R.L (Juvevir Asociación Civil v. APR Energy and Araucaria Energy)",
                    "Sabin.family.83861.0": "Municipality of Yala c/ Guerrero C. y Echeverría M.",
                    "Sabin.family.12215.0": "OAAA v. Araucaria Energy SA.",
                    "Sabin.family.55097.0": "OIKOS Red Ambiental v. Mendoza Province",
                    "Sabin.family.15269.0": "Organización de Ambientalistas Organizados v. Ministry of Environment and Sustainable Development",
                    "Sabin.family.134200.0": "Prosecutor’s Office Of District 15 Tostado v. Algoservicios S.A. — Collective Amparo Action",
                    "Sabin.family.2774.0": "Pulp Mills on the River Uruguay (Argentina v. Uruguay)",
                    "Sabin.family.9663.0": "Sacchi, et al. v. Argentina, et al.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="greenwashing (United States, 2025-2026)",
    inputs=request(
        query="greenwashing",
        labels=["jurisdiction::United States"],
        published=published_between(date(2025, 1, 1), date(2026, 12, 31)),
    ),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.121460.0": "Alzaidi v. Procter & Gamble Co.",
                    "Sabin.family.121454.0": "Bell v. R.J. Reynolds Vapor Co.",
                    "Sabin.family.109687.0": "Commissioner of the Department of Licensing & Consumer Affairs v. PepsiCo, Inc.",
                    "Sabin.family.109690.0": "Commissioner of the Department of Licensing & Consumer Affairs v. PepsiCo, Inc.",
                    "Sabin.family.121457.0": "Dean v. Procter & Gamble Co.",
                    "Sabin.family.89854.0": "Dib v. Apple Inc.",
                    "Sabin.family.121466.0": "DuPont v. Procter & Gamble Co.",
                    "Sabin.family.121469.0": "Giarrizzo v. Procter & Gamble Co.",
                    "Sabin.family.89877.0": "Kachuck Enterprises v. Mission Produce, Inc.",
                    "Sabin.family.89235.0": "Lowry v. Procter & Gamble Co.",
                    "Sabin.family.133004.0": "Maggio v. Procter & Gamble Co.",
                    "Sabin.family.91839.0": "Merrell v. Florida Crystals Corp.",
                    "Sabin.family.130972.0": "Mighty Earth v. JBS USA Food Co.",
                    "Sabin.family.132418.0": "Plastic Pollution Coalition v. Keurig Dr Pepper Inc.",
                    "Sabin.family.127066.0": "Ramos v. Amazon.com, Inc.",
                    "Sabin.family.89834.0": "Salguero v. Mondelez International, Inc.",
                    "Sabin.family.121463.0": "Willis v. Procter & Gamble Co.",
                },
                one={
                    "Sabin.family.99027.0": "State of Hawai’i v. BP p.l.c.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="endangerment finding",
    inputs=request(
        query="endangerment finding",
        published=published_between(date(2025, 1, 1), date(2026, 12, 31)),
    ),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.132808.0": "Alaska Institute for Justice v. EPA",
                    "Sabin.family.132283.0": "American Public Health Association v. EPA",
                    "Sabin.family.132810.0": "Bay Area Air Quality Management District v. EPA",
                    "Sabin.family.132297.0": "Business Climate Initiative Action d/b/a the Zero Emission Transportation Association v. EPA",
                    "Sabin.family.132584.0": "Massachusetts v. EPA",
                    "Sabin.family.132328.0": "Metropolitan Congregations United for St. Louis v. EPA",
                    "Sabin.family.132444.0": "Service Employees International Union v. EPA",
                    "Sabin.family.132295.0": "Venner v. EPA",
                },
                two={
                    "Sabin.family.98898.0": "Center for Biological Diversity v. EPA",
                    "Sabin.family.89825.0": "Environmental Defense Fund v. EPA",
                    "Sabin.family.91827.0": "Environmental Defense Fund v. U.S. Department of the Interior",
                    "Sabin.family.127034.0": "Environmental Defense Fund, Inc. v. Wright",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="climate anxiety (Czech Republic)",
    inputs=request(
        query="climate anxiety",
        labels=["jurisdiction::Czech Republic"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                two={
                    "Sabin.family.13440.0": "Klimatická žaloba ČR v. Czech Republic",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="greenwashing (no filters)",
    inputs=request("greenwashing"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.121460.0": "Alzaidi v. Procter & Gamble Co.",
                    "Sabin.family.19879.0": "ASIC v Vanguard Investments Australia Ltd",
                    "Sabin.family.126239.0": "ASIC v. Active Super",
                    "Sabin.family.121369.0": "Association for Consumer Protection v. Austrian Airlines (Greenwashing)",
                    "Sabin.family.14306.0": "Australasian Centre for Corporate Responsibility v. Santos Ltd",
                    "Sabin.family.130608.0": "Australian Securities and Investments Commission v Mercer Superannuation (Australia) Limited",
                    "Sabin.family.121454.0": "Bell v. R.J. Reynolds Vapor Co.",
                    "Sabin.family.19383.0": "Berrin v. Delta Air Lines Inc.",
                    "Sabin.family.21755.0": "Blackburn v. Etsy, Inc.",
                    "Sabin.family.121366.0": "Brau Union Österreich (Beer Malting Greenwashing)",
                    "Sabin.family.121388.0": "ClientEarth v. BlackRock",
                    "Sabin.family.132286.0": "CMA Complaint on Hydrogen Heating Greenwashing by Opportunity Green",
                    "Sabin.family.135085.0": "Danish Consumer Ombudsman (Forbrugerombudsmanden) v. KLM",
                    "Sabin.family.121457.0": "Dean v. Procter & Gamble Co.",
                    "Sabin.family.72146.0": "Deutsche Umwelthilfe v. Danone Deutschland GmbH",
                    "Sabin.family.18373.0": "Dorris v. Danone Waters of America",
                    "Sabin.family.121466.0": "DuPont v. Procter & Gamble Co.",
                    "Sabin.family.19162.0": "DWS Greenwashing",
                    "Sabin.family.131031.0": "Ellis v. Nike USA, Inc.",
                    "Sabin.family.17244.0": "FossielVrij NL v. KLM",
                    "Sabin.family.121469.0": "Giarrizzo v. Procter & Gamble Co.",
                    "Sabin.family.15967.0": "Greenpeace France and Others v. TotalEnergies SE and TotalEnergies Electricité et Gaz France",
                    "Sabin.family.72994.0": "Gyani v. Lululemon Athletica Inc.",
                    "Sabin.family.121318.0": "Instituto Brasileiro de Defesa do Consumidor (IDEC) vs Localiza Rent A CAR S/A. (Disclosure of information and greenwashing)",
                    "Sabin.family.132696.0": "Instituto Brasileiro de Defesa do Consumidor (IDEC) vs. Gol Linhas Aéreas S/A (Greenwashing in aviation)",
                    "Sabin.family.15252.0": "Italian Competition Authority Ruling Eni’s Diesel+ Advertising Campaign",
                    "Sabin.family.20436.0": "Long v. Koninklijke Luchtvaart Maatschappij, N.V.",
                    "Sabin.family.89235.0": "Lowry v. Procter & Gamble Co.",
                    "Sabin.family.133004.0": "Maggio v. Procter & Gamble Co.",
                    "Sabin.family.91839.0": "Merrell v. Florida Crystals Corp.",
                    "Sabin.family.89805.0": "Organic Consumers Association v. Fresh Del Monte Produce Inc.",
                    "Sabin.family.92124.0": "Plastic Pollution Coalition v. Danone Waters of America, LLC",
                    "Sabin.family.127066.0": "Ramos v. Amazon.com, Inc.",
                    "Sabin.family.89834.0": "Salguero v. Mondelez International, Inc.",
                    "Sabin.family.121463.0": "Willis v. Procter & Gamble Co.",
                    "Sabin.family.75724.0": "Woolard v. Glad Products Co.",
                    "Sabin.family.126241.0": "Zentrale zur Bekämpfung unlauteren Wettbewerbs v. Katjes",
                },
                two={
                    "Sabin.family.9961.0": "Commonwealth v. Exxon Mobil Corp.",
                    "Sabin.family.30280.0": "In re Maryland Office of People’s Counsel",
                    "Sabin.family.14242.0": "In re Oatly Group AB Securities Litigation",
                    "Sabin.family.121315.0": "Instituto Brasileiro de Defesa do Consumidor (IDEC) vs. Gol Linhas Aéreas S/A (Disclosure of information and greenwashing)",
                    "Sabin.family.75727.0": "Woolard v. Glad Products Co.",
                    "Sabin.family.75731.0": "Woolard v. Glad Products Co.",
                },
                one={
                    "Sabin.family.13492.0": "City of New York v. Exxon Mobil Corp.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="data center",
    inputs=request("data center"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.84984.0": "Center for Biological Diversity v. City of Pittsburg",
                    "Sabin.family.126326.0": "Colin Doyle et al. v. An Bord Pleanála",
                    "Sabin.family.134666.0": "Doyle v An Bord Pleanála (No. 3)",
                    "Sabin.family.131458.0": "Friends of the Irish Environment v. An Coimisiún Pleanála (Herbata Data Centre)",
                    "Sabin.family.132628.0": "Friends of the Irish Environment, Friends of the Earth Ireland, and ClientEarth v. Commission for Regulation of Utilities (CRU)",
                    "Sabin.family.132891.0": "In re Approving the Findings of Fact and Record of Decision for Archer Datacenters Environmental Assessment Worksheet (EAW) and Negative Dec",
                    "Sabin.family.133148.0": "Jacob v. Massachusetts Department of Environmental Protection",
                    "Sabin.family.83575.0": "Municipality of Cerrillos (Google Data Center) v/ Evaluation Commission of the Metropolitan Region",
                    "Sabin.family.133697.0": "Sierra Club v. Wisconsin Department of Natural Resources",
                },
                two={
                    "Sabin.family.133371.0": "Appalachian Voices v. Federal Energy Regulatory Commission",
                    "Sabin.family.135078.0": "Client Earth Complaint Concerning Open AI",
                },
                one={
                    "Sabin.family.132461.0": "Sierra Club v. U.S. Department of Energy",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="just transition",
    inputs=request("just transition"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.18904.0": "ADI 7332 (Policy for “just energy transition” of the State of Santa Catarina)",
                    "Sabin.family.15364.0": "Company Workers Union of Maritima & Commercial Somarco Limited and Others v Ministry of Energy",
                    "Sabin.family.83548.0": "Instituto Arayara vs Estado do Rio Grande do Sul e União Federal (Just Energy Transition on Rio Grande do Sul State)",
                    "Sabin.family.20663.0": "Instituto Preservar, AGAPAN and Núcleo Amigos da Terra vs. Federal Union and others (Climate emergency in Rio Grande do Sul state)",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.16711.0": "Women from Huasco and Others v. the Government of Chile, Ministry of Energy, Environment and Health",
                },
                two={
                    "Sabin.family.17671.0": "ADI 7095 (Complexo Termelétrico Jorge Lacerda)",
                    "Sabin.family.15119.0": "Africa Climate Alliance et al. v Minister of Mineral Resources & Energy et al. (#CancelCoal case)",
                    "Sabin.family.109894.0": "Environmental Justice Network Ireland v. Ireland",
                    "Sabin.family.134136.0": "FETARN and others vs. Voltalia Energia do Brasil Ltda. and Voltalia S/A (Socio-environmental impacts of the Serra do Mel Wind Farms)",
                    "Sabin.family.18774.0": "Office of the Inspector General and Others v. Ministry of Environment and Sustainable Development and Others",
                },
                one={
                    "Sabin.family.75398.0": "Breakfree action “End fossil finance build just transition” in Geneva, Switzerland",
                    "Sabin.family.19742.0": "Citizens and NGOs v. Ministry of Environment and Sustainable Development and Ministry of Mines and Energy",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.10960.0": "Do-Hyun Kim et al. v. South Korea",
                    "Sabin.family.131396.0": "Greenpeace Aotearoa Inc v Hiringa Energy Limited and Ballance Agri-Nutrients Limited",
                    "Sabin.family.2809.0": "In re Greenpeace Southeast Asia and Others",
                    "Sabin.family.66970.0": "Iowa v. Securities & Exchange Commission",
                    "Sabin.family.132111.0": "Just Share NPC, Aeon Investment Management (Pty) Ltd, Fossil Free South Africa v Thungela Resources limited, Companies and Intellectual Prop",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                    "Sabin.family.89224.0": "West Virginia v. James",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="plastic (no filters)",
    inputs=request("plastic"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.17697.0": "ClientEarth and others v. Flemish Region",
                    "Sabin.family.109687.0": "Commissioner of the Department of Licensing & Consumer Affairs v. PepsiCo, Inc.",
                    "Sabin.family.10703.0": "Gameros v. City of San Diego",
                    "Sabin.family.14490.0": "Greenpeace, Inc. v. Walmart Inc.",
                    "Sabin.family.14492.0": "Greenpeace, Inc. v. Walmart Inc.",
                    "Sabin.family.14650.0": "Last Beach Cleanup v. TerraCycle, Inc.",
                    "Sabin.family.14653.0": "Last Beach Cleanup v. TerraCycle, Inc.",
                    "Sabin.family.83850.0": "People v. Exxon Mobil Corp.",
                    "Sabin.family.88893.0": "People v. Exxon Mobil Corp.",
                    "Sabin.family.84991.0": "People v. PepsiCo, Inc.",
                    "Sabin.family.22473.0": "Responsible Plastic Use Coalition v. Canada (Environment and Climate Change)",
                    "Sabin.family.22513.0": "Ruling on Constitutionality of banning the distribution of non-recycled plastic bags in Oaxaca",
                    "Sabin.family.2006.0": "Save the Plastic Bag Coalition v. City of Manhattan Beach",
                    "Sabin.family.1822.0": "Save the Plastic Bag Coalition v. City of Manhattan Beach",
                    "Sabin.family.1653.0": "Save the Plastic Bag Coalition v. County of Marin",
                    "Sabin.family.14931.0": "Sierra Club v. Coca-Cola Co.",
                    "Sabin.family.89929.0": "Sierra Club v. Exxon Mobil Corp.",
                    "Sabin.family.83853.0": "Sierra Club v. ExxonMobil Corp.",
                    "Sabin.family.14928.0": "Swartz v. Coca-Cola Co.",
                },
                two={
                    "Sabin.family.135137.0": "ClientEarth v. Nestlé Poland",
                    "Sabin.family.109690.0": "Commissioner of the Department of Licensing & Consumer Affairs v. PepsiCo, Inc.",
                    "Sabin.family.16612.0": "Earth Island Institute v. BlueTriton Brands",
                    "Sabin.family.21542.0": "Earth Island Institute v. Coca-Cola Co.",
                    "Sabin.family.14153.0": "Earth Island Institute v. Coca-Cola Co.",
                    "Sabin.family.14643.0": "Earth Island Institute v. Coca-Cola Co.",
                    "Sabin.family.18830.0": "Peterson v. Glad Products Co.",
                    "Sabin.family.92124.0": "Plastic Pollution Coalition v. Danone Waters of America, LLC",
                    "Sabin.family.132418.0": "Plastic Pollution Coalition v. Keurig Dr Pepper Inc.",
                    "Sabin.family.14922.0": "Rosencrants v. Danimer Scientific, Inc.",
                    "Sabin.family.8171.0": "Smith v. Keurig Green Mountain, Inc.",
                    "Sabin.family.17590.0": "Smith v. Keurig Green Mountain, Inc.",
                    "Sabin.family.83897.0": "Swanson v. Danimer Scientific, Inc.",
                    "Sabin.family.75724.0": "Woolard v. Glad Products Co.",
                    "Sabin.family.75731.0": "Woolard v. Glad Products Co.",
                    "Sabin.family.18359.0": "Woolard v. Reynolds Consumer Products, Inc.",
                },
                one={
                    "Sabin.family.134089.0": "Haroon Farooq v. Government of Punjab",
                    "Sabin.family.13174.0": "Petition to the Inter-American Commission on Human Rights Seeking to Redress Violations of the Rights of Children in Cité Soleil, Haiti",
                    "Sabin.family.134656.0": "Sustainable Otakiri Incorporated v Whakatāne District Council and Otakiri Springs Limited",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="sustainable aviation fuel",
    inputs=request("sustainable aviation fuel"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.121369.0": "Association for Consumer Protection v. Austrian Airlines (Greenwashing)",
                    "Sabin.family.135085.0": "Danish Consumer Ombudsman (Forbrugerombudsmanden) v. KLM",
                    "Sabin.family.17244.0": "FossielVrij NL v. KLM",
                },
                two={
                    "Sabin.family.67119.0": "Complaint against Virgin Atlantic and British Airways under the OECD Guidelines brought by Possible",
                    "Sabin.family.133918.0": "DUH v. Deutsche Lufthansa AG",
                    "Sabin.family.135042.0": "Federation of German Consumer Organizations (vzbv) v. Eurowings GmbH (CO2 Compensation for Flights)",
                    "Sabin.family.132696.0": "Instituto Brasileiro de Defesa do Consumidor (IDEC) vs. Gol Linhas Aéreas S/A (Greenwashing in aviation)",
                    "Sabin.family.19072.0": "Possible v. Secretary of State for Transport; and GALBA v. SST (challenges to government’s ‘Jet Zero strategy’ for decarbonising aviation)",
                    "Sabin.family.22705.0": "Simijanovic v. Koninklijke Luchtvaart Maatschappij N.V.",
                },
                one={
                    "Sabin.family.21489.0": "ASA Ruling on 4Air LLC",
                    "Sabin.family.13107.0": "California v. EPA",
                    "Sabin.family.21024.0": "Center for Biological Diversity v. EPA",
                    "Sabin.family.21034.0": "Clean Fuels Alliance America v. EPA",
                    "Sabin.family.89860.0": "Clean Fuels Alliance America v. Zeldin",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.126323.0": "Dassault Aviation v. European Commission",
                    "Sabin.family.72147.0": "Deutsche Umwelthilfe v. Eurowings GmbH",
                    "Sabin.family.135030.0": "Dryade VZW et al. v. Commission",
                    "Sabin.family.109700.0": "Lighthiser v. Trump",
                    "Sabin.family.10505.0": "Renewable Fuels Association v. EPA",
                    "Sabin.family.13306.0": "Renewable Fuels Association v. EPA",
                    "Sabin.family.13310.0": "Renewable Fuels Association v. EPA",
                    "Sabin.family.21038.0": "Sustainable Advanced Biofuel Refiners Coalition v. EPA",
                    "Sabin.family.22702.0": "Zajac v. United Airlines, Inc.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="displacement",
    inputs=request("displacement"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.21100.0": "AF (Kiribati) | Teitiota v The Chief Executive of Ministry of Business, Innovation and Employment",
                    "Sabin.family.133164.0": "Anonymous (X) v. Ministry of the Interior and the Monza and Brinza Territorial Commission for International Protection",
                    "Sabin.family.22630.0": "Communication to Thailand on forced evictions for climate mitigation measures",
                    "Sabin.family.75704.0": "Cruz v. Garland",
                    "Sabin.family.15721.0": "I.L. v. Italian Ministry of the Interior and Attorney General at the Court of Appeal of Ancona",
                    "Sabin.family.18121.0": "Iten ELC Petition No. 007 of 2022 – Legal Advice Centre T/A Kituo cha Sheria & Anor v. Attorney General and 7 Others.",
                    "Sabin.family.67979.0": "José Noé Mendoza Bohórquez et al. v. Department of Arauca et al. (climate-induced migration as forced displacement)",
                    "Sabin.family.91930.0": "Refugee Application No. 2402656 (Refugee)",
                    "Sabin.family.10476.0": "Rights of Indigenous People in Addressing Climate-Forced Displacement",
                    "Sabin.family.10463.0": "UN Human Rights Committee Views Adopted on Teitiota Communication",
                },
                two={
                    "Sabin.family.133165.0": "Anonymous (X) v. Ministry of the Interior and the Florence Territorial Commission for International Protection",
                    "Sabin.family.131449.0": "AW (Kiribati) v Refugee and Protection Officer",
                    "Sabin.family.131412.0": "AX (Somalia) v Refugee and Protection Officer",
                    "Sabin.family.22643.0": "Communication to Pakistan concerning the ongoing forced evictions and home demolitions along Karachi’s waterways (nullahs)",
                    "Sabin.family.22645.0": "Communication to the government of Colombia about the humanitarian and environmental crisis suffered by the Afro-descendant Raizal people",
                    "Sabin.family.133159.0": "FA v. the Secretary of State for the Home Department (SSHD)",
                    "Sabin.family.2788.0": "In re: AD (Tuvalu)",
                    "Sabin.family.133160.0": "Mr. A v. Minister of the Interior",
                    "Sabin.family.2480.0": "Native Village of Kivalina v. ExxonMobil Corp.",
                    "Sabin.family.91928.0": "Refugee Application No. 2402655 (Refugee)",
                    "Sabin.family.133167.0": "X v. Commissioner General for Refugees and Stateless Persons (Arrest No 191 948 of 13 September 2017 in case RvV X / IV)",
                },
                one={
                    "Sabin.family.134654.0": "Decision C-191 of 2026 (Challenging the constitutionality of Decree 150 of 2026)",
                    "Sabin.family.10204.0": "Friends of the Earth et al. v. Total",
                    "Sabin.family.127071.0": "Friends of the Earth U.S. v. Export-Import Bank of the United States",
                    "Sabin.family.67807.0": "Greenpeace Netherlands and 8 citizens of Bonaire v. The Netherlands",
                    "Sabin.family.134374.0": "Ministério Público Federal and Instituto Preservar v. Shell Brasil Petróleo Ltda.",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="plastic (United States, 2020-2025)",
    inputs=request(
        query="plastic",
        labels=["jurisdiction::United States"],
        published=published_between(date(2020, 1, 1), date(2025, 12, 31)),
    ),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.109687.0": "Commissioner of the Department of Licensing & Consumer Affairs v. PepsiCo, Inc.",
                    "Sabin.family.14490.0": "Greenpeace, Inc. v. Walmart Inc.",
                    "Sabin.family.14492.0": "Greenpeace, Inc. v. Walmart Inc.",
                    "Sabin.family.14650.0": "Last Beach Cleanup v. TerraCycle, Inc.",
                    "Sabin.family.14653.0": "Last Beach Cleanup v. TerraCycle, Inc.",
                    "Sabin.family.83850.0": "People v. Exxon Mobil Corp.",
                    "Sabin.family.88893.0": "People v. Exxon Mobil Corp.",
                    "Sabin.family.84991.0": "People v. PepsiCo, Inc.",
                    "Sabin.family.14931.0": "Sierra Club v. Coca-Cola Co.",
                    "Sabin.family.89929.0": "Sierra Club v. Exxon Mobil Corp.",
                    "Sabin.family.83853.0": "Sierra Club v. ExxonMobil Corp.",
                    "Sabin.family.14928.0": "Swartz v. Coca-Cola Co.",
                },
                two={
                    "Sabin.family.109690.0": "Commissioner of the Department of Licensing & Consumer Affairs v. PepsiCo, Inc.",
                    "Sabin.family.16612.0": "Earth Island Institute v. BlueTriton Brands",
                    "Sabin.family.14153.0": "Earth Island Institute v. Coca-Cola Co.",
                    "Sabin.family.21542.0": "Earth Island Institute v. Coca-Cola Co.",
                    "Sabin.family.14643.0": "Earth Island Institute v. Coca-Cola Co.",
                    "Sabin.family.14834.0": "Perri v. Croskrey",
                    "Sabin.family.18830.0": "Peterson v. Glad Products Co.",
                    "Sabin.family.92124.0": "Plastic Pollution Coalition v. Danone Waters of America, LLC",
                    "Sabin.family.132418.0": "Plastic Pollution Coalition v. Keurig Dr Pepper Inc.",
                    "Sabin.family.14922.0": "Rosencrants v. Danimer Scientific, Inc.",
                    "Sabin.family.83897.0": "Swanson v. Danimer Scientific, Inc.",
                    "Sabin.family.75724.0": "Woolard v. Glad Products Co.",
                    "Sabin.family.75731.0": "Woolard v. Glad Products Co.",
                    "Sabin.family.18359.0": "Woolard v. Reynolds Consumer Products, Inc.",
                },
                one={
                    "Sabin.family.10578.0": "Center for Biological Diversity v. U.S. Army Corps of Engineers",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="carbon credits",
    inputs=request("carbon credits"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.7581.0": "Aldabe v. Environmental Services, Inc.",
                    "Sabin.family.19866.0": "AMOREMA e AMORETGRAP vs. Sustainable Carbon and others (Carbon credits and Extractive Reserves)",
                    "Sabin.family.127009.0": "Anew Ventures II, LLC v. Terra Global Investment Management, LLC",
                    "Sabin.family.127003.0": "Anew Ventures II, LLC v. Terra Global Investment Management, LLC",
                    "Sabin.family.2521.0": "Australian Competition and Consumer Commission v. Prime Carbon Pty. Ltd.",
                    "Sabin.family.17022.0": "Carbonext Tecnologia em Soluções Ambientais Ltda. v. Amazon Imóveis (Voluntary Carbon Market)",
                    "Sabin.family.83821.0": "Commodity Futures Trading Commission v. Newcombe",
                    "Sabin.family.90097.0": "Federal Public Prosecutor’s Office v. State of Amazonas and FUNAI (Carbon Credits and Violation of Prior Consultation)",
                    "Sabin.family.126899.0": "Federal Public Prosecutor’s Office vs. Federal Government, State of Pará, and CAAP (International carbon credit contract in Pará and illegal",
                    "Sabin.family.89406.0": "Francisco dos Santos Sampaio v. FEMARH and Glicério Marcos Fernandes Pereira (Carbon Credits and Violation of Prior Consultation)",
                    "Sabin.family.2253.0": "International Finance Corp. v. Korat Waste to Energy Co.",
                    "Sabin.family.20916.0": "Members of Indigenous community “Gran Cumbal” v. SVP Business SAS, Global Consulting and Assessment Services SA, Deutsche Certification Body",
                    "Sabin.family.134647.0": "Nonuya de Villazul Indigenous Community v. Oxigreen SAS",
                    "Sabin.family.121360.0": "Osman & 164 others (Suing on Their Behalf and Behalf of Residents of Merri Sub-County, Chari and Cherab Wards in Isiolo County) v. Northern",
                    "Sabin.family.19309.0": "Pirá Paraná Indigenous Council and Association of Indigenous Traditional Authorities of river Pirá Paraná “ACAIPI” v. Ministry of Environmen",
                    "Sabin.family.21846.0": "Public Defender’s Office of the State of Pará vs. Associação dos Ribeirinhos e Moradores and others (Project 2620 carbon credits and “forest",
                    "Sabin.family.21842.0": "Public Defender’s Office of the State of Pará vs. Brazil AGFOR LLC and others (Project 2252 carbon credits and “forest carbon grabbing”)",
                    "Sabin.family.21844.0": "Public Defender’s Office of the State of Pará vs. Floyd Promoção e Representação LTDA and others (Project 981 carbon credits and “forest car",
                    "Sabin.family.21840.0": "Public Defender’s Office of the State of Pará vs. RMDLT Property Group and others (Project 997 carbon credits and “forest carbon grabbing”)",
                    "Sabin.family.130796.0": "Tuxa Ta Pame vs. União Federal, Funai e Wildlife Works Brasil (Carbon credits and adequate prior consultation with the indigenous community)",
                    "Sabin.family.83784.0": "United States v. Newcombe",
                    "Sabin.family.83818.0": "United States v. Steele",
                    "Sabin.family.69188.0": "Zero Carbon Holdings, LLC v. Aspiration Partners, Inc.",
                },
                two={
                    "Sabin.family.77614.0": "Beijing Grassland Alliance Environmental Protection Center v. Xingyi Shangcheng Power Generation Company Limited",
                    "Sabin.family.19383.0": "Berrin v. Delta Air Lines Inc.",
                    "Sabin.family.18356.0": "Carbon Market Watch v. FIFA",
                    "Sabin.family.2834.0": "CF Partners (UK) LLP v. Barclays Bank PLC",
                    "Sabin.family.91936.0": "Charles IFE Pty Ltd v Domestic Offsets Integrity Commission",
                    "Sabin.family.75312.0": "CleanFuture, Inc. v. Motive Energy, Inc.",
                    "Sabin.family.126991.0": "Global Carbon Opportunity (Cayman) Fund Ltd. v. CME Group Inc.",
                    "Sabin.family.121341.0": "Kichwa v. MINAM",
                    "Sabin.family.75184.0": "Roseland Plantation, L.L.C. v. U.S. Fish & Wildlife Service",
                    "Sabin.family.134185.0": "Sasenyi Multipurpose Co-operative Society Ltd v Rukinga Ranching Company Ltd",
                },
                one={
                    "Sabin.family.109761.0": "Brazilian Emissions Trading System and Insurers",
                    "Sabin.family.5331.0": "California Chamber of Commerce v. State Air Resources Board",
                    "Sabin.family.19336.0": "RCC Ruling on Shell “Drive CO2 neutral” 1",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="expert witness",
    inputs=request(
        query="expert witness",
        labels=["country::USA"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.14271.0": "Conservation Law Foundation v. Equilon Enterprises LLC",
                    "Sabin.family.11089.0": "Held v. State",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.8045.0": "People of the State of New York v. Exxon Mobil Corp.",
                },
                two={
                    "Sabin.family.91943.0": "Advocates for a Cleaner Tacoma v. Puget Sound Clean Air Agency",
                    "Sabin.family.134960.0": "Bellows Falls Hydroelectric Project Water Quality Certification",
                    "Sabin.family.7461.0": "City of San Francisco v. Exxon Mobil Corp.",
                    "Sabin.family.5510.0": "Cole v. Collier",
                    "Sabin.family.14274.0": "Conservation Law Foundation v. Pike Fuels LP",
                    "Sabin.family.5617.0": "Conservation Law Foundation, Inc. v. Shell Oil Products US",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.7238.0": "Exxon Mobil Corp. v. Healey",
                    "Sabin.family.1943.0": "Green Mountain Chrysler Plymouth Dodge Jeep v. Crombie",
                    "Sabin.family.21145.0": "Held v. State",
                    "Sabin.family.133148.0": "Jacob v. Massachusetts Department of Environmental Protection",
                    "Sabin.family.109700.0": "Lighthiser v. Trump",
                    "Sabin.family.6468.0": "Lighthouse Resources Inc. v. Inslee",
                    "Sabin.family.17110.0": "Louisiana v. U.S. Department of Energy",
                    "Sabin.family.4697.0": "Mann v. National Review, Inc.",
                    "Sabin.family.42.0": "Murray Energy Corp. v. Pruitt",
                    "Sabin.family.7664.0": "Oakland Bulk & Oversized Terminal, LLC v. City of Oakland",
                    "Sabin.family.6185.0": "Portland Pipe Line Corp. v. City of South Portland",
                    "Sabin.family.30286.0": "Shoalwater Bay Indian Tribe v. Exxon Mobil Corp.",
                    "Sabin.family.133442.0": "Southern Alliance for Clean Energy v. North Carolina Utilities Commission",
                    "Sabin.family.66950.0": "Spence v. American Airlines, Inc.",
                    "Sabin.family.3701.0": "St. Bernard Parish Government v. United States",
                    "Sabin.family.5981.0": "State v. Taylor",
                    "Sabin.family.69316.0": "Texas Citizens United for Rehabilitation of Errants, Inc. v. Lumpkin",
                    "Sabin.family.5335.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.408.0": "Washington v. Brockway",
                    "Sabin.family.89224.0": "West Virginia v. James",
                },
                one={
                    "Sabin.family.132491.0": "Alliance for the Wild Rockies v. James",
                    "Sabin.family.89896.0": "California Attorneys, Administrative Law Judges and Hearing Officers in State Employment v. California State Personnel Board",
                    "Sabin.family.11377.0": "California Natural Resources Agency v. Ross",
                    "Sabin.family.11077.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.131548.0": "Energy Transfer LP v. Gion",
                    "Sabin.family.13293.0": "Florida v. Georgia",
                    "Sabin.family.66970.0": "Iowa v. Securities & Exchange Commission",
                    "Sabin.family.68304.0": "Metro v. Exxon Mobil Corp.",
                    "Sabin.family.3785.0": "Ramirez v. Exxon Mobil Corp.",
                    "Sabin.family.316.0": "St. Bernard Parish Government v. United States",
                    "Sabin.family.134929.0": "Texas Citizens United for Rehabilitation of Errants, Inc. v. Lumpkin",
                    "Sabin.family.99012.0": "United States v. New York",
                    "Sabin.family.7290.0": "United States v. U.S. District Court for the District of Oregon",
                    "Sabin.family.14069.0": "Washington State Dairy Federation v. Washington Department of Ecology",
                    "Sabin.family.69.0": "West Virginia v. EPA",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="expert",
    inputs=request(
        query="expert",
        labels=[
            "concept::Q218",
            "jurisdiction::United States",
        ],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.14271.0": "Conservation Law Foundation v. Equilon Enterprises LLC",
                    "Sabin.family.11089.0": "Held v. State",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.8045.0": "People of the State of New York v. Exxon Mobil Corp.",
                },
                two={
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.134465.0": "Friends of the Earth v. Export-Import Bank of the United States",
                    "Sabin.family.1943.0": "Green Mountain Chrysler Plymouth Dodge Jeep v. Crombie",
                    "Sabin.family.133148.0": "Jacob v. Massachusetts Department of Environmental Protection",
                    "Sabin.family.14255.0": "Juliana v. United States",
                    "Sabin.family.132471.0": "Kvek v. Cushman & Wakefield, US, Inc.",
                    "Sabin.family.109700.0": "Lighthiser v. Trump",
                    "Sabin.family.6468.0": "Lighthouse Resources Inc. v. Inslee",
                    "Sabin.family.4697.0": "Mann v. National Review, Inc.",
                    "Sabin.family.42.0": "Murray Energy Corp. v. Pruitt",
                    "Sabin.family.7664.0": "Oakland Bulk & Oversized Terminal, LLC v. City of Oakland",
                    "Sabin.family.6185.0": "Portland Pipe Line Corp. v. City of South Portland",
                    "Sabin.family.3785.0": "Ramirez v. Exxon Mobil Corp.",
                    "Sabin.family.134882.0": "Securities & Exchange Commission v. Institutional Shareholder Services, Inc.",
                    "Sabin.family.30286.0": "Shoalwater Bay Indian Tribe v. Exxon Mobil Corp.",
                    "Sabin.family.66950.0": "Spence v. American Airlines, Inc.",
                    "Sabin.family.5335.0": "United States v. U.S. District Court for District of Oregon",
                    "Sabin.family.89224.0": "West Virginia v. James",
                },
                one={
                    "Sabin.family.9440.0": "American Lung Association v. EPA",
                    "Sabin.family.132283.0": "American Public Health Association v. EPA",
                    "Sabin.family.12389.0": "California v. Regan",
                    "Sabin.family.11077.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.6107.0": "City of Oakland v. BP p.l.c.",
                    "Sabin.family.133975.0": "Environmental Defense Fund v. National Science Foundation",
                    "Sabin.family.134770.0": "Healthy Gulf v. Burgum",
                    "Sabin.family.134749.0": "Institutional Shareholder Services, Inc. v. Drummond",
                    "Sabin.family.66970.0": "Iowa v. Securities & Exchange Commission",
                    "Sabin.family.66981.0": "Liberty Energy, Inc. v. Securities & Exchange Commission",
                    "Sabin.family.13529.0": "Louisiana v. Biden",
                    "Sabin.family.67155.0": "National Legal & Policy Center v. Securities & Exchange Commission",
                    "Sabin.family.2480.0": "Native Village of Kivalina v. ExxonMobil Corp.",
                    "Sabin.family.67000.0": "Ohio Bureau of Workers’ Compensation v. Securities & Exchange Commission",
                    "Sabin.family.66996.0": "Sierra Club v. U.S. Securities & Exchange Commission",
                    "Sabin.family.134261.0": "State of Nebraska v. First Street Technology, Inc.",
                    "Sabin.family.12224.0": "State v. BP America Inc.",
                    "Sabin.family.134773.0": "Upper Peninsula Environmental Coalition v. Schultz",
                    "Sabin.family.132295.0": "Venner v. EPA",
                    "Sabin.family.69.0": "West Virginia v. EPA",
                    "Sabin.family.66979.0": "West Virginia v. U.S. Securities & Exchange Commission",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="consumer protection",
    inputs=request(
        query="consumer protection",
        labels=["country::USA"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.132563.0": "City of New York v. Exxon Mobil Corp.",
                    "Sabin.family.13954.0": "City of New York v. Exxon Mobil Corp.",
                    "Sabin.family.13492.0": "City of New York v. Exxon Mobil Corp.",
                    "Sabin.family.9961.0": "Commonwealth v. Exxon Mobil Corp.",
                    "Sabin.family.14112.0": "Connecticut v. Exxon Mobil Corp.",
                    "Sabin.family.12835.0": "Connecticut v. Exxon Mobil Corp.",
                    "Sabin.family.11693.0": "District of Columbia v. Exxon Mobil Corp.",
                    "Sabin.family.18493.0": "District of Columbia v. Exxon Mobil Corp.",
                    "Sabin.family.11933.0": "District of Columbia v. Exxon Mobil Corp.",
                    "Sabin.family.10213.0": "Massachusetts v. Exxon Mobil Corp.",
                    "Sabin.family.11929.0": "Minnesota v. American Petroleum Institute",
                    "Sabin.family.13961.0": "Minnesota v. American Petroleum Institute",
                    "Sabin.family.43862.0": "People v. JBS USA Food Co.",
                    "Sabin.family.67038.0": "State ex rel. Skrmetti v. Blackrock, Inc.",
                    "Sabin.family.12230.0": "State v. Exxon Mobil Corp.",
                    "Sabin.family.14517.0": "Vermont v. Exxon Mobil Corp.",
                    "Sabin.family.14813.0": "Vermont v. Exxon Mobil Corp.",
                },
                two={
                    "Sabin.family.11931.0": "Beyond Pesticides v. Exxon Mobil Corp.",
                    "Sabin.family.11594.0": "Beyond Pesticides v. Exxon Mobil Corp.",
                    "Sabin.family.109690.0": "Commissioner of the Department of Licensing & Consumer Affairs v. PepsiCo, Inc.",
                    "Sabin.family.109687.0": "Commissioner of the Department of Licensing & Consumer Affairs v. PepsiCo, Inc.",
                    "Sabin.family.21542.0": "Earth Island Institute v. Coca-Cola Co.",
                    "Sabin.family.14153.0": "Earth Island Institute v. Coca-Cola Co.",
                    "Sabin.family.7722.0": "Exxon Mobil Corp. v. Healey",
                    "Sabin.family.7238.0": "Exxon Mobil Corp. v. Healey",
                    "Sabin.family.5528.0": "Exxon Mobil Corp. v. Office of the Attorney General",
                    "Sabin.family.5530.0": "Exxon Mobil Corp. v. Office of the Attorney General",
                    "Sabin.family.2399.0": "Exxon Mobil Corp. v. Schneiderman",
                    "Sabin.family.131513.0": "Herold v. Chevron Corp.",
                    "Sabin.family.13416.0": "In re Exxon Mobil Corp.",
                    "Sabin.family.89235.0": "Lowry v. Procter & Gamble Co.",
                    "Sabin.family.7431.0": "Mayor & City Council of Baltimore v. BP p.l.c.",
                    "Sabin.family.89805.0": "Organic Consumers Association v. Fresh Del Monte Produce Inc.",
                    "Sabin.family.127066.0": "Ramos v. Amazon.com, Inc.",
                    "Sabin.family.133137.0": "State of West Virginia ex rel. McCuskey v. Institutional Shareholder Services, Inc.",
                    "Sabin.family.134267.0": "State v. Glass, Lewis & Co., LLC",
                    "Sabin.family.127121.0": "Suncor Energy (U.S.A.) Inc. v. County Commissioners of Boulder County",
                    "Sabin.family.84965.0": "Texas v. BlackRock, Inc.",
                    "Sabin.family.18359.0": "Woolard v. Reynolds Consumer Products, Inc.",
                },
                one={
                    "Sabin.family.11077.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.12224.0": "State v. BP America Inc.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="depression",
    inputs=request(
        query="depression",
        labels=["jurisdiction::Belgium"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                two={
                    "Sabin.family.2660.0": "VZW Klimaatzaak v. Kingdom of Belgium & Others",
                },
                one={
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="climate anxiety (Belgium)",
    inputs=request(
        query="climate anxiety",
        labels=["jurisdiction::Belgium"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.2660.0": "VZW Klimaatzaak v. Kingdom of Belgium & Others",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="anxiety",
    inputs=request(
        query="anxiety",
        labels=["jurisdiction::Czech Republic"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                two={
                    "Sabin.family.13440.0": "Klimatická žaloba ČR v. Czech Republic",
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
                    "Sabin.family.10960.0": "Do-Hyun Kim et al. v. South Korea",
                    "Sabin.family.6393.0": "Future Generations v. Ministry of the Environment and Others",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.14255.0": "Juliana v. United States",
                    "Sabin.family.11817.0": "Neubauer, et al. v. Germany",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                },
                two={
                    "Sabin.family.20335.0": "ADO 54 (Amazon Deforestation)",
                    "Sabin.family.17092.0": "ADPF 746 (Fires in the Pantanal and the Amazon Forest)",
                    "Sabin.family.15119.0": "Africa Climate Alliance et al. v Minister of Mineral Resources & Energy et al. (#CancelCoal case)",
                    "Sabin.family.4680.0": "Blades v. California",
                    "Sabin.family.135040.0": "BUND et al. v. Germany (Fossil Fuels, CCS and Gas Power Plants)",
                    "Sabin.family.18894.0": "Children of Austria v. Austria",
                    "Sabin.family.21145.0": "Held v. State",
                    "Sabin.family.11089.0": "Held v. State",
                    "Sabin.family.12742.0": "Institute of Amazonian Studies v. Brazil",
                    "Sabin.family.20663.0": "Instituto Preservar, AGAPAN and Núcleo Amigos da Terra vs. Federal Union and others (Climate emergency in Rio Grande do Sul state)",
                    "Sabin.family.130610.0": "Juliana Youth v. United States of America (Jóvenes ex Juliana v. Estados Unidos de América)",
                    "Sabin.family.130600.0": "Kim et al. v. POSCO",
                    "Sabin.family.9909.0": "La Rose v. His Majesty the King",
                    "Sabin.family.109700.0": "Lighthiser v. Trump",
                    "Sabin.family.9321.0": "Maria Khan et al. v. Federation of Pakistan et al.",
                    "Sabin.family.5084.0": "Martinez v. Colorado",
                    "Sabin.family.10208.0": "Mathur et al. v. His Majesty the King in Right of Ontario",
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                    "Sabin.family.15254.0": "Nuestros Derechos al Futuro y Medio Ambiente Sano et. al., v. Mexico (Unconstitutionality of the reform to the Electric Industry Law)",
                    "Sabin.family.12697.0": "PSB et al. v. Brazil (on deforestation and human rights)",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.9663.0": "Sacchi, et al. v. Argentina, et al.",
                    "Sabin.family.16978.0": "State ADI 0804739-62.2021.8.22.0000 (Jaci-Paraná Extractive Reserve and Guajará-Mirim State Park)",
                    "Sabin.family.2823.0": "Urgenda Foundation v. State of the Netherlands",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                    "Sabin.family.77616.0": "Youth Climate Case Japan for Tomorrow",
                    "Sabin.family.10460.0": "Álvarez et al v. Peru",
                },
                one={
                    "Sabin.family.77614.0": "Beijing Grassland Alliance Environmental Protection Center v. Xingyi Shangcheng Power Generation Company Limited",
                    "Sabin.family.18615.0": "Citizens Caring for the Future v. Haaland",
                    "Sabin.family.17175.0": "Clara Leonel Ramos and others vs. State of São Paulo and others (Families for the Climate and Fridays for Future question IncentivAuto Program)",
                    "Sabin.family.134709.0": "Complaint to UN Special Rapporteur regarding Australia (Generation Justice)",
                    "Sabin.family.14547.0": "Deutsche Umwelthilfe (DUH) v. Mercedes-Benz AG",
                    "Sabin.family.69167.0": "Electric Generators for a Sensible Transition v. EPA",
                    "Sabin.family.11477.0": "Fridays for Future Estonia v. Eesti Energia",
                    "Sabin.family.67124.0": "Green Connection NPC and Another v Minister of Forestry, Fisheries and the Environment and Others",
                    "Sabin.family.132407.0": "Greenidge Generation LLC v. New York State Department of Environmental Conservation",
                    "Sabin.family.69157.0": "Ohio v. EPA",
                    "Sabin.family.14177.0": "South Durban Community Environmental Alliance v. Minister of Environment and Others",
                    "Sabin.family.13447.0": "West Virginia v. EPA",
                    "Sabin.family.69.0": "West Virginia v. EPA",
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
                    "Sabin.family.6520.0": "A Request for an Advisory Opinion from the Inter-American Court of Human Rights Concerning the Interpretation of Article 1(1), 4(1) and 5(1)",
                    "Sabin.family.9128.0": "Daniel Billy and others v Australia (Torres Strait Islanders Petition)",
                    "Sabin.family.12109.0": "Duarte Agostinho and Others v. Portugal and 32 Other States",
                    "Sabin.family.15547.0": "Greenpeace Nordic and Others v. Norway",
                    "Sabin.family.2809.0": "In re Greenpeace Southeast Asia and Others",
                    "Sabin.family.11817.0": "Neubauer, et al. v. Germany",
                    "Sabin.family.2612.0": "Petition To The Inter-American Commission on Human Rights Seeking Relief From Violations Resulting from Global Warming Caused By Acts and Om",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.9663.0": "Sacchi, et al. v. Argentina, et al.",
                    "Sabin.family.10463.0": "UN Human Rights Committee Views Adopted on Teitiota Communication",
                    "Sabin.family.2823.0": "Urgenda Foundation v. State of the Netherlands",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                    "Sabin.family.11394.0": "Youth Verdict v. Waratah Coal",
                },
                two={
                    "Sabin.family.55378.0": "AFIEGO et al. v. Total",
                    "Sabin.family.18245.0": "Anton Foley and others v Sweden (Aurora Case)",
                    "Sabin.family.12737.0": "Center for Food and Adequate Living Rights et al. v. Tanzania and Uganda",
                    "Sabin.family.15778.0": "ClientEarth v Poland (on behalf of P.N.)",
                    "Sabin.family.22649.0": "Communication to France about the continued development of mega-basin projects",
                    "Sabin.family.22652.0": "Communications to Australia and three Australian companies concerning the fossil fuel activities of Woodside Energy",
                    "Sabin.family.131379.0": "Friends of the Earth and Others v. the United Kingdom",
                    "Sabin.family.17532.0": "Greenpeace v. Ministry of Energy and Others (on the Energy Sector Program 2022)",
                    "Sabin.family.11476.0": "Hearing on Climate Change Before the Inter-American Commission on Human Rights",
                    "Sabin.family.130610.0": "Juliana Youth v. United States of America (Jóvenes ex Juliana v. Estados Unidos de América)",
                    "Sabin.family.5249.0": "Marangopoulos Foundation for Human Rights (MFHR) v. Greece",
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                    "Sabin.family.19555.0": "Opinion of the National Human Rights Commission on the climate crisis and human rights",
                    "Sabin.family.19961.0": "Opinion of the National Human Rights Commission on the Constitutional Complaints on Constitutionality of Carbon Neutrality Act",
                    "Sabin.family.5082.0": "Petition to the Inter-American Commission on Human Rights Seeking Relief from Violations of the Rights of Arctic Athabaskan Peoples Resultin",
                    "Sabin.family.13174.0": "Petition to the Inter-American Commission on Human Rights Seeking to Redress Violations of the Rights of Children in Cité Soleil, Haiti",
                    "Sabin.family.19309.0": "Pirá Paraná Indigenous Council and Association of Indigenous Traditional Authorities of river Pirá Paraná “ACAIPI” v. Ministry of Environmen",
                    "Sabin.family.133326.0": "Poelina et al. v Australia (the ‘Hard Truths Case’)",
                    "Sabin.family.12697.0": "PSB et al. v. Brazil (on deforestation and human rights)",
                    "Sabin.family.10476.0": "Rights of Indigenous People in Addressing Climate-Forced Displacement",
                    "Sabin.family.84283.0": "Senior Citizens v. Korea",
                    "Sabin.family.16700.0": "Violations of human rights by to Federation of Bosnia Herzegovina (BiH) and China due to coal fired plants in BiH",
                    "Sabin.family.2660.0": "VZW Klimaatzaak v. Kingdom of Belgium & Others",
                },
                one={
                    "Sabin.family.126330.0": "Humans Right and Peace for Bangladesh v. Bangladesh and Others",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="scope 3",
    inputs=request("scope 3"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.42884.0": "Chamber of Commerce of the United States of America v. California Air Resources Board",
                    "Sabin.family.103964.0": "Greenpeace UK and Uplift v. Secretary of State for Energy Security and Net Zero and the North Sea Transition Authority",
                    "Sabin.family.130612.0": "MACH Energy Australia Pty Ltd v. Denman Aberdeen Muswellbrook Scone Healthy Environment Group Inc",
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                    "Sabin.family.103965.0": "Morris and Marcus v. Environmental Protection Agency",
                    "Sabin.family.15115.0": "R (Finch on behalf of the Weald Action Group & Others) v. Surrey County Council (& Others)",
                },
                two={
                    "Sabin.family.17478.0": "Asmania et al. vs Holcim",
                    "Sabin.family.130675.0": "Chamber of Commerce of the United States of America v. Sanchez",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.14541.0": "Deutsche Umwelthilfe (DUH) v. Bayerische Motoren Werke AG (BMW)",
                    "Sabin.family.135134.0": "Doctors for Environment (Australia) Inc. v. National Offshore Petroleum Safety and Environmental Management Authority (No 2)",
                    "Sabin.family.12902.0": "Friends of the Earth v. UK Export Finance",
                    "Sabin.family.2563.0": "Gray v. Minister for Planning",
                    "Sabin.family.126621.0": "Greenpeace Australia Pacific Limited v Woodside Energy Group Ltd",
                    "Sabin.family.18236.0": "Greenpeace v. North Sea Transition Authority",
                    "Sabin.family.72994.0": "Gyani v. Lululemon Athletica Inc.",
                    "Sabin.family.18839.0": "Heritage Foundation v. U.S. Securities & Exchange Commission",
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.66970.0": "Iowa v. Securities & Exchange Commission",
                    "Sabin.family.134411.0": "Italian Competition Authority v. Infinite Styles Services Co. Ltd (SHEIN)",
                    "Sabin.family.16019.0": "Kaiser, et al. v. Volkswagen AG",
                    "Sabin.family.12895.0": "KEPCO Bylong Australia v. Independent Planning Commission and Bylong Valley Protection Alliance",
                    "Sabin.family.66981.0": "Liberty Energy, Inc. v. Securities & Exchange Commission",
                    "Sabin.family.133068.0": "Milieudefensie et al. v. Shell plc (No New Oil and Gas Fields Case)",
                    "Sabin.family.67155.0": "National Legal & Policy Center v. Securities & Exchange Commission",
                    "Sabin.family.9313.0": "Notre Affaire à Tous et al. v. TotalEnergies SE",
                    "Sabin.family.67000.0": "Ohio Bureau of Workers’ Compensation v. Securities & Exchange Commission",
                    "Sabin.family.12132.0": "Sharma and others v. Minister for the Environment",
                    "Sabin.family.66996.0": "Sierra Club v. U.S. Securities & Exchange Commission",
                    "Sabin.family.66979.0": "West Virginia v. U.S. Securities & Exchange Commission",
                    "Sabin.family.2649.0": "Xstrata Coal Queensland Pty. Ltd. and Others v. Friends of the Earth – Brisbane and Others",
                    "Sabin.family.11394.0": "Youth Verdict v. Waratah Coal",
                },
                one={
                    "Sabin.family.20663.0": "Instituto Preservar, AGAPAN and Núcleo Amigos da Terra vs. Federal Union and others (Climate emergency in Rio Grande do Sul state)",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.18240.0": "Municipality of Bayamón v. Exxon Mobil Corp.",
                    "Sabin.family.130625.0": "Oakey Coal Action Alliance Inc v New Acland Coal Pty Ltd",
                    "Sabin.family.127377.0": "Oceana v Energy Secretary and another",
                    "Sabin.family.134718.0": "R(oao (1)Save Hemsby Coastline, (2) Students Organising for Sustainability UK, (3) Tipping Point UK) v Secretary of State for Energy and Net Zero",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.18416.0": "Request for an Advisory Opinion submitted by the Commission of Small Island States on Climate Change and International Law",
                    "Sabin.family.30286.0": "Shoalwater Bay Indian Tribe v. Exxon Mobil Corp.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="duty of care",
    inputs=request("duty of care"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.14765.0": "Pabai Pabai and Guy Paul Kabai v. Commonwealth of Australia",
                    "Sabin.family.12132.0": "Sharma and others v. Minister for the Environment",
                    "Sabin.family.10954.0": "Smith v. Fonterra Co-Operative Group Limited",
                    "Sabin.family.2823.0": "Urgenda Foundation v. State of the Netherlands",
                    "Sabin.family.2660.0": "VZW Klimaatzaak v. Kingdom of Belgium & Others",
                    "Sabin.family.131420.0": "We Are Nature.Brussels and others v. Brussels-Capital Region",
                },
                two={
                    "Sabin.family.18687.0": "Allhoff-Cramer v. Volkswagen AG",
                    "Sabin.family.18696.0": "ClientEarth v. Shell’s Board of Directors",
                    "Sabin.family.13435.0": "Envol Vert et al. v. Casino",
                    "Sabin.family.10204.0": "Friends of the Earth et al. v. Total",
                    "Sabin.family.13004.0": "Greenpeace Netherlands v. State of the Netherlands",
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.16019.0": "Kaiser, et al. v. Volkswagen AG",
                    "Sabin.family.84287.0": "Kim Min et al. v. Kim Tae-Hyun et al.",
                    "Sabin.family.3648.0": "Luciano Lliuya v. RWE AG",
                    "Sabin.family.133068.0": "Milieudefensie et al. v. Shell plc (No New Oil and Gas Fields Case)",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                    "Sabin.family.9313.0": "Notre Affaire à Tous et al. v. TotalEnergies SE",
                    "Sabin.family.18777.0": "Notre Affaire à Tous Les Amis de la Terre, and Oxfam France v. BNP Paribas",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.17694.0": "Smith v. Attorney-General",
                    "Sabin.family.134175.0": "Tangoio Developments Ltd v Hastings District Council",
                    "Sabin.family.77616.0": "Youth Climate Case Japan for Tomorrow",
                },
                one={
                    "Sabin.family.109684.0": "Bark v. Pizarro",
                    "Sabin.family.12144.0": "City of Hoboken v. Exxon Mobil Corp.",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.3593.0": "Greenpeace Nordic Ass’n v. Ministry of Petroleum and Energy (People v Arctic Oil)",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.130610.0": "Juliana Youth v. United States of America (Jóvenes ex Juliana v. Estados Unidos de América)",
                    "Sabin.family.132471.0": "Kvek v. Cushman & Wakefield, US, Inc.",
                    "Sabin.family.7431.0": "Mayor & City Council of Baltimore v. BP p.l.c.",
                    "Sabin.family.8347.0": "Notre Affaire à Tous and Others v. France",
                    "Sabin.family.3649.0": "PUSH Sweden, Nature and Youth Sweden and Others v. Government of Sweden",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.1479.0": "Shupak v. Reed",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="nepa",
    inputs=request("nepa"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.11894.0": "Alaska Community Action on Toxics v. Council on Environmental Quality",
                    "Sabin.family.12165.0": "California v. Council on Environmental Quality",
                    "Sabin.family.1147.0": "Center for Biological Diversity v. U.S. Department of State",
                    "Sabin.family.15863.0": "Eagle County v. Surface Transportation Board",
                    "Sabin.family.12511.0": "Iowa Citizens for Community Improvement v. Council on Environmental Quality",
                    "Sabin.family.103810.0": "Iowa v. Council on Environmental Quality",
                    "Sabin.family.68855.0": "Iowa v. Council on Environmental Quality",
                    "Sabin.family.16536.0": "Natural Resources Defense Council, Inc. v. DeJoy",
                    "Sabin.family.67140.0": "Seven County Infrastructure Coalition v. Eagle County",
                    "Sabin.family.3528.0": "Sierra Club v. Federal Energy Regulatory Commission",
                    "Sabin.family.14808.0": "Whitewater Draw Natural Resource Conservation District v. Mayorkas",
                    "Sabin.family.11897.0": "Wild Virginia v. Council on Environmental Quality",
                    "Sabin.family.2974.0": "WildEarth Guardians v. Haaland",
                },
                two={
                    "Sabin.family.12659.0": "Alatna Village Council v. Padgett",
                    "Sabin.family.14250.0": "Allco Renewable Energy Ltd. v. Haaland (Vineyard Wind)",
                    "Sabin.family.7956.0": "Appalachian Voices v. Bodman",
                    "Sabin.family.13563.0": "Arizona v. Mayorkas",
                    "Sabin.family.19403.0": "Center for Biological Diversity v. Federal Aviation Administration",
                    "Sabin.family.9592.0": "Center for Biological Diversity v. Haaland",
                    "Sabin.family.11565.0": "Center for Biological Diversity v. U.S. Bureau of Reclamation",
                    "Sabin.family.133989.0": "Center for Biological Diversity v. U.S. Bureau of Reclamation",
                    "Sabin.family.10900.0": "Center for Community Action & Environmental Justice v. Federal Aviation Administration",
                    "Sabin.family.5012.0": "Citizens for Clean Energy v. U.S. Department of Interior",
                    "Sabin.family.13157.0": "Clinch Coalition v. U.S. Forest Service",
                    "Sabin.family.8696.0": "Dakota Rural Action v. U.S. Department of Agriculture",
                    "Sabin.family.15335.0": "Diné Citizens Against Ruining Our Environment v. Haaland",
                    "Sabin.family.9602.0": "Diné Citizens Against Ruining the Environment v. Haaland",
                    "Sabin.family.68439.0": "Friends of the Earth v. Granholm",
                    "Sabin.family.14374.0": "Friends of the Earth v. Haaland",
                    "Sabin.family.21075.0": "Golden Gate Village Resident Council v. County of Marin",
                    "Sabin.family.8385.0": "Indigenous Environmental Network v. U.S. Department of State",
                    "Sabin.family.9155.0": "Institute for Fisheries Resources v. U.S. Food & Drug Administration",
                    "Sabin.family.10329.0": "Montana Environmental Information Center v. Haaland",
                    "Sabin.family.11576.0": "National Wildlife Federation v. U.S. Army Corps of Engineers",
                    "Sabin.family.12986.0": "Safe Skies Clean Water Wisconsin, Inc. v. National Guard Bureau",
                    "Sabin.family.13338.0": "Sierra Club v. U.S. Army Corps of Engineers",
                    "Sabin.family.132463.0": "Sierra Club v. Wright",
                    "Sabin.family.46189.0": "Signal Peak Energy, LLC v. Haaland",
                    "Sabin.family.16479.0": "St. Johns Riverkeeper v. U.S. Army Corps of Engineers",
                    "Sabin.family.433.0": "Western Watersheds Project v. Schneider",
                    "Sabin.family.5545.0": "Whitewater Draw Natural Resource Conservation District v. Johnson",
                    "Sabin.family.13133.0": "WildEarth Guardians v. Haaland",
                },
                one={
                    "Sabin.family.10912.0": "Southern Environmental Law Center v. Council on Environmental Quality",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="paris agreement",
    inputs=request("paris agreement"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.7481.0": "Friends of the Earth and Others v. Secretary of State for Transport",
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.11817.0": "Neubauer, et al. v. Germany",
                    "Sabin.family.121574.0": "PAICC v. Iceland (NDC Disclosure)",
                    "Sabin.family.121579.0": "PAICC v. The Holy See NDC (NDC Disclosure)",
                    "Sabin.family.6173.0": "Plan B Earth and Others v. The Secretary of State for Business, Energy, and Industrial Strategy",
                    "Sabin.family.18857.0": "Pruitt v. Biden",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.18416.0": "Request for an Advisory Opinion submitted by the Commission of Small Island States on Climate Change and International Law",
                    "Sabin.family.13429.0": "Six Youths v. Minister of Environment and Others",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                },
                two={
                    "Sabin.family.14016.0": "A Sud et al. v. Italy",
                    "Sabin.family.11365.0": "BankTrack, et al. vs. ING Bank",
                    "Sabin.family.6142.0": "Competitive Enterprise Institute v. U.S. Department of State",
                    "Sabin.family.134408.0": "Complaint to the European Commission regarding Aotearoa New Zealand",
                    "Sabin.family.10960.0": "Do-Hyun Kim et al. v. South Korea",
                    "Sabin.family.12885.0": "Elliott-Smith v. Secretary of State for Business, Energy and Industrial Strategy et al.",
                    "Sabin.family.10341.0": "Energy Policy Advocates v. U.S. Department of State",
                    "Sabin.family.72172.0": "Friends of the Earth US vs. Export-Import Bank of the United States",
                    "Sabin.family.12902.0": "Friends of the Earth v. UK Export Finance",
                    "Sabin.family.67807.0": "Greenpeace Netherlands and 8 citizens of Bonaire v. The Netherlands",
                    "Sabin.family.12221.0": "Greenpeace v. Spain I",
                    "Sabin.family.14167.0": "Greenpeace v. Spain II",
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.20663.0": "Instituto Preservar, AGAPAN and Núcleo Amigos da Terra vs. Federal Union and others (Climate emergency in Rio Grande do Sul state)",
                    "Sabin.family.13440.0": "Klimatická žaloba ČR v. Czech Republic",
                    "Sabin.family.14174.0": "Lawyers for Climate Action NZ Incorporated v. The Climate Change Commission",
                    "Sabin.family.130612.0": "MACH Energy Australia Pty Ltd v. Denman Aberdeen Muswellbrook Scone Healthy Environment Group Inc",
                    "Sabin.family.133068.0": "Milieudefensie et al. v. Shell plc (No New Oil and Gas Fields Case)",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                    "Sabin.family.8347.0": "Notre Affaire à Tous and Others v. France",
                    "Sabin.family.9313.0": "Notre Affaire à Tous et al. v. TotalEnergies SE",
                    "Sabin.family.18777.0": "Notre Affaire à Tous Les Amis de la Terre, and Oxfam France v. BNP Paribas",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.9663.0": "Sacchi, et al. v. Argentina, et al.",
                    "Sabin.family.89902.0": "Texas Public Policy Foundation v. U.S. Department of State",
                    "Sabin.family.2660.0": "VZW Klimaatzaak v. Kingdom of Belgium & Others",
                },
                one={
                    "Sabin.family.10466.0": "Citizens’ Committee on the Kobe Coal-Fired Power Plant v. Japan",
                    "Sabin.family.6014.0": "Competitive Enterprise Institute v. U.S. Department of State",
                    "Sabin.family.121415.0": "Eau de Paris v. Bridge Energies and the Prefect of Seine-et-Marne",
                    "Sabin.family.126621.0": "Greenpeace Australia Pacific Limited v Woodside Energy Group Ltd",
                    "Sabin.family.15967.0": "Greenpeace France and Others v. TotalEnergies SE and TotalEnergies Electricité et Gaz France",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.18621.0": "Texas Public Policy Foundation v. U.S. Department of Commerce",
                    "Sabin.family.18625.0": "Texas Public Policy Foundation v. U.S. Department of Energy",
                    "Sabin.family.18628.0": "Texas Public Policy Foundation v. U.S. Department of State",
                    "Sabin.family.5686.0": "Trustees for the Time Being of the GroundWork Trust v. Minister of Environmental Affairs, KiPower (Pty) Ltd, and Others",
                    "Sabin.family.9964.0": "United States v. California",
                    "Sabin.family.10363.0": "Yokosuka Climate Case",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name='"public nuisance"',
    inputs=request('"public nuisance"'),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.2420.0": "American Electric Power Co. v. Connecticut",
                    "Sabin.family.2476.0": "California v. General Motors Corp.",
                    "Sabin.family.4447.0": "California v. General Motors Corp.",
                    "Sabin.family.6229.0": "City of New York v. BP p.l.c.",
                    "Sabin.family.8193.0": "City of New York v. Chevron Corp.",
                    "Sabin.family.6107.0": "City of Oakland v. BP p.l.c.",
                    "Sabin.family.8567.0": "City of Oakland v. BP p.l.c.",
                    "Sabin.family.21978.0": "City of Oakland v. BP p.l.c.",
                    "Sabin.family.2419.0": "Connecticut v. American Electric Power Co.",
                    "Sabin.family.4361.0": "Connecticut v. American Electric Power Co.",
                    "Sabin.family.67809.0": "Maxey and Hallam v R",
                    "Sabin.family.7431.0": "Mayor & City Council of Baltimore v. BP p.l.c.",
                    "Sabin.family.2480.0": "Native Village of Kivalina v. ExxonMobil Corp.",
                    "Sabin.family.10954.0": "Smith v. Fonterra Co-Operative Group Limited",
                },
                two={
                    "Sabin.family.55.0": "California ex rel. South Coast Air Quality Management District v. Southern California Gas Co.",
                    "Sabin.family.13039.0": "Chevron Corp. v. City of Oakland",
                    "Sabin.family.12227.0": "City of Charleston v. Brabham Oil Co.",
                    "Sabin.family.12144.0": "City of Hoboken v. Exxon Mobil Corp.",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.6936.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.84462.0": "In re Fuel Industry Climate Cases",
                    "Sabin.family.7162.0": "King County v. BP p.l.c.",
                    "Sabin.family.6894.0": "King County v. BP p.l.c.",
                    "Sabin.family.109696.0": "Leon v. Exxon Mobil Corp.",
                    "Sabin.family.9388.0": "Mayor & City Council of Baltimore v. BP p.l.c.",
                    "Sabin.family.5712.0": "People of State of California v. BP p.l.c. (Oakland)",
                    "Sabin.family.6105.0": "People of State of California v. BP p.l.c. (San Francisco)",
                    "Sabin.family.5709.0": "People of State of California v. BP p.l.c. (San Francisco)",
                    "Sabin.family.131686.0": "R v Hallam and others (Appellants)",
                    "Sabin.family.9906.0": "R v Roberts",
                    "Sabin.family.30286.0": "Shoalwater Bay Indian Tribe v. Exxon Mobil Corp.",
                    "Sabin.family.12224.0": "State v. BP America Inc.",
                    "Sabin.family.127121.0": "Suncor Energy (U.S.A.) Inc. v. County Commissioners of Boulder County",
                    "Sabin.family.16082.0": "Wilkey v. WED Portsmouth One, LLC",
                },
                one={
                    "Sabin.family.17534.0": "Centre for Oil Pollution Watch (COPW) v. Nigerian National Petroleum Corporation (NNPC)",
                    "Sabin.family.15373.0": "R. v Brown (Extinction Rebellion protest, London City Airport)",
                    "Sabin.family.99012.0": "United States v. New York",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="energy charter treaty",
    inputs=request("energy charter treaty"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.22576.0": "Belenergia v. Italy",
                    "Sabin.family.89747.0": "Charanne B.V. and Construction Investments S.A.R.L. v. Spain",
                    "Sabin.family.126725.0": "Eiser Infrastructure Limited and Energía Solar Luxembourg S.à r.l. v. Kingdom of Spain",
                    "Sabin.family.84168.0": "GreenX Metals Limited (formerly Prairie Mining Limited) v. Republic of Poland",
                    "Sabin.family.89522.0": "Infrastructure Services Luxembourg S.À.R.L. and Energia Termosolar B.V. (formerly Antin Infrastructure Services Luxembourg S.À.R.L. and Anti",
                    "Sabin.family.13734.0": "Rockhopper v. Italy",
                    "Sabin.family.13168.0": "RWE v. the Netherlands",
                    "Sabin.family.132130.0": "Shell PLC v. Kingdom of the Netherlands",
                    "Sabin.family.17410.0": "Soubeste and Others v. Austria and 11 Other States",
                    "Sabin.family.13733.0": "Strabag and others v. Germany",
                    "Sabin.family.13745.0": "Uniper v. the Netherlands",
                },
                two={
                    "Sabin.family.13741.0": "9REN Holding v. Spain",
                    "Sabin.family.89744.0": "Antaris Solar GmbH and Dr. Michael Göde v. The Czech Republic",
                    "Sabin.family.89493.0": "Baywa r.e. Renewable Energy GMBH and Baywa r.e. Asset Holding GMBH v. Kingdom of Spain",
                    "Sabin.family.22579.0": "Blusun v Italy",
                    "Sabin.family.126717.0": "Cavalum SPGS v. Spain",
                    "Sabin.family.13739.0": "CEF Energia v. Italy",
                    "Sabin.family.126890.0": "Cube Infrastructure Fund SICAV and others v. Kingdom of Spain",
                    "Sabin.family.126872.0": "Encavis AG, Fano Solar 1 S.R.L., De Stern 10 S.R.L. and Others v. Italian Republic",
                    "Sabin.family.13737.0": "Eskosol v. Italy",
                    "Sabin.family.13735.0": "Greentech and Novenergia v. Italy",
                    "Sabin.family.13743.0": "Isolux v. Spain",
                    "Sabin.family.126894.0": "Masdar Solar & Wind Cooperatief U.A. v. Kingdom of Spain",
                    "Sabin.family.126721.0": "Natland Investment Group N.V., Capamera Limited, G.I.H.G. Limited and Radiance Energy Holding S.À.R.L. v. The Czech Republic",
                    "Sabin.family.126611.0": "Republic of Azerbaijan v. Republic of Armenia",
                    "Sabin.family.22577.0": "Silver Ridge v Italy",
                    "Sabin.family.22580.0": "Sun Reserve v Italy",
                    "Sabin.family.13731.0": "The PV Investors v. Spain",
                    "Sabin.family.126886.0": "Voltaic Network GMBH v. The Czech Republic",
                },
                one={
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.89224.0": "West Virginia v. James",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="precautionary principle",
    inputs=request("precautionary principle"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.2689.0": "Afton Chemical Limited v. Secretary of State for Transport",
                    "Sabin.family.17686.0": "Challenging criteria and technical requirements to perform fracking in Colombia",
                    "Sabin.family.2561.0": "Gippsland Coastal Board v. South Gippsland Shire Council",
                    "Sabin.family.2565.0": "Greenpeace Australia Ltd. v. Redbank Power Co.",
                    "Sabin.family.134645.0": "Individual v. Municipality of Carrillo and Others",
                    "Sabin.family.55097.0": "OIKOS Red Ambiental v. Mendoza Province",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.2823.0": "Urgenda Foundation v. State of the Netherlands",
                    "Sabin.family.2660.0": "VZW Klimaatzaak v. Kingdom of Belgium & Others",
                },
                two={
                    "Sabin.family.6520.0": "A Request for an Advisory Opinion from the Inter-American Court of Human Rights Concerning the Interpretation of Article 1(1), 4(1) and 5(1)",
                    "Sabin.family.134146.0": "ADI 7467 (Atmospheric Emissions from Offshore Platforms)",
                    "Sabin.family.2510.0": "Aldous v. Greater Taree City Council and Another",
                    "Sabin.family.15773.0": "Atrato River Decision T-622/16 of November 10, 2016",
                    "Sabin.family.92076.0": "Australian Conservation Foundation Incorporated v Minister for the Environment",
                    "Sabin.family.19106.0": "Austria v. European Commission",
                    "Sabin.family.5286.0": "Cadzow Enterprises Pty Ltd v Port Phillip County Council",
                    "Sabin.family.127405.0": "City of Bucaramanga et al. v. Ministry of Environment et al.",
                    "Sabin.family.15771.0": "Combeima River case of September 14, 2020",
                    "Sabin.family.135030.0": "Dryade VZW et al. v. Commission",
                    "Sabin.family.15652.0": "DS-593: European Union — Certain measures concerning palm oil and oil palm crop-based biofuels",
                    "Sabin.family.15272.0": "Greenpeace Argentina et. al., v. Argentina et. al.",
                    "Sabin.family.15270.0": "Guillermo Tristan Montenegro v. Ministry of Environment and Sustainable Development",
                    "Sabin.family.14426.0": "Instituto Preservar et. al. v. Copelmi Mineração Ltda. and IBAMA",
                    "Sabin.family.20663.0": "Instituto Preservar, AGAPAN and Núcleo Amigos da Terra vs. Federal Union and others (Climate emergency in Rio Grande do Sul state)",
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                    "Sabin.family.15269.0": "Organización de Ambientalistas Organizados v. Ministry of Environment and Sustainable Development",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.18416.0": "Request for an Advisory Opinion submitted by the Commission of Small Island States on Climate Change and International Law",
                    "Sabin.family.10485.0": "Ruling on Modification to Ethanol Fuel Rule",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                },
                one={
                    "Sabin.family.19864.0": "ADI 7146 (Regime of environmental protected areas in urban areas)",
                    "Sabin.family.132624.0": "ADI 7916 (General Law on Environmental Licensing)",
                    "Sabin.family.132626.0": "ADI 7919 (General Law on Environmental Licensing and Law on Special Environmental Licensing)",
                    "Sabin.family.20335.0": "ADO 54 (Amazon Deforestation)",
                    "Sabin.family.131391.0": "ADPF 1201 (Fires in the Cerrado and Atlantic Forest)",
                    "Sabin.family.134158.0": "ADPF 743 (Fires in the Pantanal and Amazon)",
                    "Sabin.family.20339.0": "ADPF 755 (Federal environmental sanctioning process)",
                    "Sabin.family.22451.0": "ADPF 934 (Transfer of funds to PRODES Cerrado)",
                    "Sabin.family.10960.0": "Do-Hyun Kim et al. v. South Korea",
                    "Sabin.family.19974.0": "FARN v. Ministry of the Environment and Sustainable Development",
                    "Sabin.family.3593.0": "Greenpeace Nordic Ass’n v. Ministry of Petroleum and Energy (People v Arctic Oil)",
                    "Sabin.family.133068.0": "Milieudefensie et al. v. Shell plc (No New Oil and Gas Fields Case)",
                    "Sabin.family.11669.0": "PSB et al. v. Brazil (on Amazon Fund)",
                    "Sabin.family.12697.0": "PSB et al. v. Brazil (on deforestation and human rights)",
                    "Sabin.family.16978.0": "State ADI 0804739-62.2021.8.22.0000 (Jaci-Paraná Extractive Reserve and Guajará-Mirim State Park)",
                    "Sabin.family.2637.0": "Thornton v. Adelaide Hill Council",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="ecocide",
    inputs=request("ecocide"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.14633.0": "The Planet v. Bolsonaro",
                },
                two={
                    "Sabin.family.13586.0": "R v. Bramwell et al (“The Shell Six case”)",
                    "Sabin.family.18930.0": "Shailendra Prasad Ambedkar v. Office of Prime Minister et. al.",
                },
                one={
                    "Sabin.family.14788.0": "DeIuliis v. Engel",
                    "Sabin.family.131548.0": "Energy Transfer LP v. Gion",
                    "Sabin.family.131189.0": "Federal Prosecution Service (MPF) v. Adailton Guimarães Mota and Alexandre Garcia Serrano — Environmental Public Civil Action (Illegal Deforestation in Novo…",
                    "Sabin.family.131944.0": "Federal Prosecution Service (MPF) v. Alceu Fuzari Souza; Edeler Cornelio Fuzari Junior; Ildo Pedro Pelissari and Larson Rafael Conti",
                    "Sabin.family.131585.0": "Federal Prosecution Service (MPF) v. Alexandre Boriezeska. Public Civil Action",
                    "Sabin.family.131930.0": "Federal Prosecution Service (MPF) v. Alexandre Nuernberg Masiero; Joao Batista Rosa da Silva; Jonisval Daros Bercan and Juraci Celestino de",
                    "Sabin.family.131221.0": "Federal Prosecution Service (MPF) v. Amarildo de Castro; João Antônio Paranhos; Marcel Sartori; and Wilson Jesus Pereira de Melo — Environme",
                    "Sabin.family.131141.0": "Federal Prosecution Service (MPF) v. Amazonia Agroindústria Ltda. — Environmental Public Civil Action (Illegal Deforestation in Guajará, Amazonas)",
                    "Sabin.family.131289.0": "Federal Prosecution Service (MPF) v. Antonia Goncalves Andrade; Jose Carlos de Queiroz; Marcilon Oliveira Alves and Nilson Aparecido Ribeiro",
                    "Sabin.family.131129.0": "Federal Prosecution Service (MPF) v. Aristoteles Socrates Onassis, Luiz Carlos Corso, Maria do Bom Conselho Ermino da Silva, and Pacheco Comércio de Laticínios…",
                    "Sabin.family.130925.0": "Federal Prosecution Service (MPF) v. Aristoteles Socrates Onassis; Luiz Carlos Corso; Maria do Bom Conselho Ermino da Silva; and Pacheco Comércio de Laticínios…",
                    "Sabin.family.131218.0": "Federal Prosecution Service (MPF) v. Carlos Gomes; Elido Elias Manfrin; Jaco Lopes de Paula; and Mhaique Henrique de Paula — Environmental P",
                    "Sabin.family.131157.0": "Federal Prosecution Service (MPF) v. Daniel Barbosa de Sales; João Januário de Freitas Neto; Manoel Carneiro Francalim; and Associação Novo Encanto de…",
                    "Sabin.family.131280.0": "Federal Prosecution Service (MPF) v. Daniela Luiza Fonseca Mourão; José Nilson de Carvalho; Lidia Diniz Borba; and Natanael da Silva Dias —",
                    "Sabin.family.131219.0": "Federal Prosecution Service (MPF) v. David Ferreira Ribeiro; Magali Cristina Martinhago Kappke; Osvaldo Rodrigues de Souza; and Wanderson Be",
                    "Sabin.family.131285.0": "Federal Prosecution Service (MPF) v. Doralino dos Prazeres Marques; Eliane Rodrigues; Israel Campos da Costa; and Paulo Ricardo Pamplona da",
                    "Sabin.family.131160.0": "Federal Prosecution Service (MPF) v. Débora Rosa Costa and Estanilao Rodrigues dos Santos — Environmental Public Civil Action (Illegal Defor",
                    "Sabin.family.131201.0": "Federal Prosecution Service (MPF) v. Ednei do Nascimento da Costa; Eliana Bezerra de Vasconcelos; Omacio da Silva Batista; and Stefany Allen",
                    "Sabin.family.131131.0": "Federal Prosecution Service (MPF) v. Edson dos Santos Corsino; Silvia Vicente Borges; and Acara Agrohevea Indústria, Comércio e Serviços Ltda. — Environmental…",
                    "Sabin.family.131942.0": "Federal Prosecution Service (MPF) v. Edvaldo Estevao Menezes; Joao Rocha; Luiz Bernardo and Vaninho Marques Alves da Silva",
                    "Sabin.family.131187.0": "Federal Prosecution Service (MPF) v. Eliel Martins Gonçalves and Erli Martins Gonçalves — Environmental Public Civil Action (Illegal Deforestation in Lábrea,…",
                    "Sabin.family.131928.0": "Federal Prosecution Service (MPF) v. Everaldo da Silva Cabral; Junior Jose Clebis; Luiz Bernardo and Maria Osvaldina de Souza",
                    "Sabin.family.131133.0": "Federal Prosecution Service (MPF) v. Fabiel da Costa; Helena Elias Dib; Nicanor Lemes dos Santos; and Rosiquepolo Holding S/A — Environmental Public Civil…",
                    "Sabin.family.131920.0": "Federal Prosecution Service (MPF) v. Flavio Rocha de Freitas; Hernane Elias da Rocha; Maxcione Rosa Dutra and Thiago Domingos Pereira",
                    "Sabin.family.131213.0": "Federal Prosecution Service (MPF) v. Franco Luziano Rodrigues Borges and Marcelo Dutra Saldanha — Environmental Public Civil Action (Illegal Deforestation in…",
                    "Sabin.family.131938.0": "Federal Prosecution Service (MPF) v. Hans Werner Heinrichs; Izabel Martins Sobrinho; Nikasio da Costa Alves Argolo and Nilson Florintino",
                    "Sabin.family.131971.0": "Federal Prosecution Service (MPF) v. Helton Cardoso Pignataro; Ivanilda Francisca de Souza and Jose Luiz Zamparoni",
                    "Sabin.family.131198.0": "Federal Prosecution Service (MPF) v. Josué Rodrigues da Silva; Márcia Melo da Silva Monteiro; Nilton Oliveira de Moura; and Romildo do Nasci",
                    "Sabin.family.131193.0": "Federal Prosecution Service (MPF) v. Kleiton Cezar Costa and Paulo Roberto Valgr — Environmental Public Civil Action (Illegal Deforestation",
                    "Sabin.family.131917.0": "Federal Prosecution Service (MPF) v. Leocir Copercini; Marcos Antonio Ramos and Maria da Conceicao Farias da Silva",
                    "Sabin.family.131913.0": "Federal Prosecution Service (MPF) v. Lucas Vinicius Jacomasso; Marcus Adriano Evangelista Ferreira; Nilson Coelho de Souza and Osmar Alves",
                    "Sabin.family.131212.0": "Federal Prosecution Service (MPF) v. Neilson da Silva Azevedo — Environmental Public Civil Action (Illegal Deforestation in Maués, Amazonas)",
                    "Sabin.family.131953.0": "Federal Prosecution Service (MPF) v. Pedro Jacob Polita",
                    "Sabin.family.131583.0": "Federal Prosecution Service (MPF) v. Vilmar Ferraz Leal Silva. Public Civil Action.",
                    "Sabin.family.131232.0": "Federal Prosecution Service v. Alexandre Boriesezka and David Freire Filho — Environmental Public Civil Action (Illegal Deforestation in Can",
                    "Sabin.family.131162.0": "Federal Prosecution Service v. Kleiton Cezar Costa and Paulo Roberto Valgr — Environmental Public Civil Action (Illegal Deforestation in Can",
                    "Sabin.family.89877.0": "Kachuck Enterprises v. Mission Produce, Inc.",
                    "Sabin.family.134374.0": "Ministério Público Federal and Instituto Preservar v. Shell Brasil Petróleo Ltda.",
                    "Sabin.family.19343.0": "NZ Students for Climate Solutions and UK Youth Climate Coalition v. Board of BP",
                    "Sabin.family.132120.0": "Observatório do Clima e outros vs. IBAMA, Petrobras e União Federal (Revocation of the Operating License for drilling at the mouth of the Am",
                    "Sabin.family.17541.0": "Plan B.Earth and Others v United Kingdom",
                    "Sabin.family.11669.0": "PSB et al. v. Brazil (on Amazon Fund)",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="carbon budget",
    inputs=request("carbon budget"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.10960.0": "Do-Hyun Kim et al. v. South Korea",
                    "Sabin.family.14174.0": "Lawyers for Climate Action NZ Incorporated v. The Climate Change Commission",
                    "Sabin.family.11817.0": "Neubauer, et al. v. Germany",
                    "Sabin.family.15609.0": "R (oao Friends of the Earth) v. Secretary of State for Business Energy and Industrial Strategy",
                    "Sabin.family.22327.0": "R(Friends of the Earth Ltd) v Secretary of State for Energy Security and Net Zero; ClientEarth v SSESNZ; Good Law Project v SSESNZ (challeng",
                    "Sabin.family.134715.0": "R(on the application of The Carbon Reckoning Legal Project Ltd) v Secretary of State for Energy Security and Net Zero",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                },
                two={
                    "Sabin.family.14659.0": "Barbara Metz et al., v. Wintershall Dea AG",
                    "Sabin.family.135040.0": "BUND et al. v. Germany (Fossil Fuels, CCS and Gas Power Plants)",
                    "Sabin.family.83491.0": "Community Law and Mediation Centre and others v. Ireland",
                    "Sabin.family.14541.0": "Deutsche Umwelthilfe (DUH) v. Bayerische Motoren Werke AG (BMW)",
                    "Sabin.family.14547.0": "Deutsche Umwelthilfe (DUH) v. Mercedes-Benz AG",
                    "Sabin.family.12885.0": "Elliott-Smith v. Secretary of State for Business, Energy and Industrial Strategy et al.",
                    "Sabin.family.19078.0": "Friends of the Earth v. Secretary of State for Levelling Up, Housing and Communities; and South Lakeland Action on Climate Change v. SSLUHC",
                    "Sabin.family.131462.0": "Friends of the Irish Environment v. An Coimisiún Pleanála (Galway Ring Road Planning Decision)",
                    "Sabin.family.67803.0": "Friends of the Irish Environment v. Government of Ireland",
                    "Sabin.family.131432.0": "Greenpeace e.V. and Germanwatch e.V. v. Germany (Failure to adopt effective climate measures in transport sector)",
                    "Sabin.family.67807.0": "Greenpeace Netherlands and 8 citizens of Bonaire v. The Netherlands",
                    "Sabin.family.14430.0": "Greenpeace v. United Kingdom",
                    "Sabin.family.131427.0": "High Court challenge to Luton Airport expansion",
                    "Sabin.family.13440.0": "Klimatická žaloba ČR v. Czech Republic",
                    "Sabin.family.9909.0": "La Rose v. His Majesty the King",
                    "Sabin.family.126804.0": "Lee and others vs. Legislative Yuan (Constitutional Case)",
                    "Sabin.family.126810.0": "Liao and others v. Ministry of Environment (Administrative Case)",
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.133068.0": "Milieudefensie et al. v. Shell plc (No New Oil and Gas Fields Case)",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                    "Sabin.family.54797.0": "Min-A Park v. South Korea",
                    "Sabin.family.8347.0": "Notre Affaire à Tous and Others v. France",
                    "Sabin.family.18777.0": "Notre Affaire à Tous Les Amis de la Terre, and Oxfam France v. BNP Paribas",
                    "Sabin.family.19961.0": "Opinion of the National Human Rights Commission on the Constitutional Complaints on Constitutionality of Carbon Neutrality Act",
                    "Sabin.family.22324.0": "R (Boswell) v Secretary of State for Transport (A47 road extension)",
                    "Sabin.family.22915.0": "R(Packham) v Secretary of State for Energy Security and Net Zero and Secretary of State for Transport (challenge to the ‘new approach to Net Zero’)",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.16018.0": "Steinmetz, et al. v. Germany",
                    "Sabin.family.77617.0": "Steinmetz, et al. v. Germany III",
                    "Sabin.family.2823.0": "Urgenda Foundation v. State of the Netherlands",
                    "Sabin.family.2660.0": "VZW Klimaatzaak v. Kingdom of Belgium & Others",
                    "Sabin.family.77616.0": "Youth Climate Case Japan for Tomorrow",
                },
                one={
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.14255.0": "Juliana v. United States",
                    "Sabin.family.132597.0": "Klimatická žaloba ČR v. Czech Republic (ECtHR)",
                    "Sabin.family.9313.0": "Notre Affaire à Tous et al. v. TotalEnergies SE",
                    "Sabin.family.4972.0": "Ridhima Pandey v. Union of India",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="slapp",
    inputs=request("slapp"),
    metadata={"intent": "topic"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.8913.0": "Energy Transfer LP v. Greenpeace International",
                    "Sabin.family.123672.0": "Greenpeace International v. Energy Transfer",
                    "Sabin.family.131481.0": "JBS vs. Greenpeace and WAP (Inhibition of environmental and climate protests)",
                    "Sabin.family.22364.0": "Shell v. Greenpeace",
                    "Sabin.family.72118.0": "TotalEnergies v Greenpeace France (SLAPP case)",
                    "Sabin.family.134703.0": "Woodside Energy Ltd & Ors v Morrissey & Ors",
                },
                two={
                    "Sabin.family.127112.0": "City & County of Honolulu v. Chevron Corp.",
                    "Sabin.family.134695.0": "Commissioner of NSW Police v Anne Hodgson trading as Rising Tide",
                    "Sabin.family.16808.0": "Commonwealth v. Exxon Mobil Corp.",
                    "Sabin.family.133888.0": "Compensation claims by climate activists — Hamburg Airport",
                    "Sabin.family.3651.0": "Competitive Enterprise Institute v. Mann",
                    "Sabin.family.9340.0": "Competitive Enterprise Institute v. Mann",
                    "Sabin.family.131548.0": "Energy Transfer LP v. Gion",
                    "Sabin.family.15091.0": "Exxon Mobil Corp. v. Commonwealth",
                    "Sabin.family.43334.0": "Jacobson v. Clack",
                    "Sabin.family.6000.0": "Jacobson v. National Academy of Sciences",
                    "Sabin.family.4697.0": "Mann v. National Review, Inc.",
                    "Sabin.family.9342.0": "National Review, Inc. v. Mann",
                    "Sabin.family.5962.0": "Resolute Forest Products, Inc. v. Greenpeace International",
                    "Sabin.family.2406.0": "Resolute Forest Products, Inc. v. Greenpeace International",
                    "Sabin.family.11690.0": "State v. American Petroleum Institute",
                    "Sabin.family.14554.0": "Stossel v. Meta Platforms, Inc.",
                    "Sabin.family.16452.0": "Wigington v. MacMartin",
                },
                one={
                    "Sabin.family.84496.0": "Blumm v. Northwest Natural Gas Co.",
                    "Sabin.family.18577.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.1274.0": "United States Virgin Islands Office of the Attorney General v. ExxonMobil Corp.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name='"national climate assessment"',
    inputs=request('"national climate assessment"'),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.463.0": "Center for Biological Diversity v. Brennan",
                    "Sabin.family.6017.0": "Center for Biological Diversity v. National Oceanic and Atmospheric Administration",
                    "Sabin.family.14255.0": "Juliana v. United States",
                },
                two={
                    "Sabin.family.9440.0": "American Lung Association v. EPA",
                    "Sabin.family.132283.0": "American Public Health Association v. EPA",
                    "Sabin.family.6107.0": "City of Oakland v. BP p.l.c.",
                    "Sabin.family.11297.0": "Competitive Enterprise Institute v. National Highway Traffic Safety Administration",
                    "Sabin.family.14271.0": "Conservation Law Foundation v. Equilon Enterprises LLC",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.109700.0": "Lighthiser v. Trump",
                    "Sabin.family.132165.0": "Lighthiser v. Trump",
                    "Sabin.family.6784.0": "Reynolds v. Florida",
                    "Sabin.family.8404.0": "Sagoonick v. State",
                    "Sabin.family.9958.0": "Union of Concerned Scientists v. National Highway Traffic Safety Administration",
                    "Sabin.family.132295.0": "Venner v. EPA",
                    "Sabin.family.13447.0": "West Virginia v. EPA",
                },
                one={
                    "Sabin.family.16109.0": "350 Montana v. Haaland",
                    "Sabin.family.19566.0": "Center for Biological Diversity v. Haaland",
                    "Sabin.family.6114.0": "Clean Air Council v. United States",
                    "Sabin.family.5617.0": "Conservation Law Foundation, Inc. v. Shell Oil Products US",
                    "Sabin.family.6936.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.133975.0": "Environmental Defense Fund v. National Science Foundation",
                    "Sabin.family.10344.0": "Environmental Defense Fund v. U.S. Department of the Interior",
                    "Sabin.family.130610.0": "Juliana Youth v. United States of America (Jóvenes ex Juliana v. Estados Unidos de América)",
                    "Sabin.family.68416.0": "Kentucky v. EPA",
                    "Sabin.family.9633.0": "Rhode Island v. Shell Oil Products Co.",
                    "Sabin.family.98966.0": "Sagoonick v. State of Alaska",
                    "Sabin.family.99027.0": "State of Hawai’i v. BP p.l.c.",
                    "Sabin.family.67002.0": "Texas v. EPA",
                    "Sabin.family.2974.0": "WildEarth Guardians v. Haaland",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="damages",
    inputs=request("damages"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.2470.0": "Comer v. Murphy Oil USA, Inc.",
                    "Sabin.family.2473.0": "Comer v. Murphy Oil USA, Inc.",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.8913.0": "Energy Transfer LP v. Greenpeace International",
                    "Sabin.family.19769.0": "Federal Environment Agency (IBAMA) v. Madeira Nova Aliança Ltda.",
                    "Sabin.family.11007.0": "Federal Environmental Agency (IBAMA) v. Siderúrgica São Luiz Ltd. and Martins",
                    "Sabin.family.21268.0": "IBAMA v. Dirceu Kruger (Illegal deforestation in the Amazon and climate damage)",
                    "Sabin.family.21174.0": "IBAMA vs. Brandão e Jovino",
                    "Sabin.family.21176.0": "IBAMA vs. Minerva Ribeiro de Barros e Genesisagro S/A",
                    "Sabin.family.109696.0": "Leon v. Exxon Mobil Corp.",
                    "Sabin.family.3648.0": "Luciano Lliuya v. RWE AG",
                    "Sabin.family.134316.0": "Middlesex County v. Exxon Mobil Corp.",
                    "Sabin.family.2480.0": "Native Village of Kivalina v. ExxonMobil Corp.",
                },
                two={
                    "Sabin.family.11077.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.8193.0": "City of New York v. Chevron Corp.",
                    "Sabin.family.134236.0": "Clean Energy Fund of Texas v. United States",
                    "Sabin.family.132238.0": "Climate Justice Case",
                    "Sabin.family.6936.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.126890.0": "Cube Infrastructure Fund SICAV and others v. Kingdom of Spain",
                    "Sabin.family.89457.0": "Energy Transfer LP v. Gion",
                    "Sabin.family.131548.0": "Energy Transfer LP v. Gion",
                    "Sabin.family.131156.0": "Federal Prosecution Service (MPF) v. Josinei Cristina Sousa Silva; Sheila Schultz de Barros; and Telar Empreendimentos e Participações Ltda. — Environmental…",
                    "Sabin.family.131209.0": "Federal Prosecution Service (MPF) v. Ledita Maria da Silva Messias and Paulo Henrique Soares da Silva — Environmental Public Civil Action (Illegal…",
                    "Sabin.family.131153.0": "Federal Prosecution Service (MPF) v. Valdiceia Cisconetti; Aroeira Administradora de Bens Próprios Ltda.; Cezar Antonio Grecco; and Izael dos Santos Tavares —…",
                    "Sabin.family.84864.0": "Federal Public Prosecutor’s Office v. Daniel Matias (Deforestation and climate damage in the PAE Antimary)",
                    "Sabin.family.84841.0": "Federal Public Prosecutor’s Office v. Joel de Souza (Deforestation and climate damage in the PAE Antimary)",
                    "Sabin.family.89103.0": "Federal Public Prosecutor’s Office v. Jorginei Anjos Batista (Deforestation and climate damage in the Antimary PAE)",
                    "Sabin.family.84855.0": "Federal Public Prosecutor’s Office v. José Barbosa de Araújo (Deforestation and climate damage in the PAE Antimary)",
                    "Sabin.family.84872.0": "Federal Public Prosecutor’s Office v. José Silva (Deforestation and climate damage in the Antimary PAE)",
                    "Sabin.family.84845.0": "Federal Public Prosecutor’s Office v. Nilma Félix (Deforestation and climate damage in the PAE Antimary)",
                    "Sabin.family.89034.0": "Federal Public Prosecutor’s Office v. Tauane Camurça do Vale (Deforestation and climate damage in the PAE Antimary)",
                    "Sabin.family.123672.0": "Greenpeace International v. Energy Transfer",
                    "Sabin.family.89975.0": "Greenpeace International v. Gion",
                    "Sabin.family.84541.0": "IBAMA v. Estate of Celestino Alecio and others (Deforestation and climate damage in Ulianópolis)",
                    "Sabin.family.84532.0": "ICMBio v. Sandra Silveira and others (Deforestation and climate damage in the Jamanxim National Forest)",
                    "Sabin.family.84462.0": "In re Fuel Industry Climate Cases",
                    "Sabin.family.134240.0": "Indiana Community Action Association Inc. v. United States",
                    "Sabin.family.89522.0": "Infrastructure Services Luxembourg S.À.R.L. and Energia Termosolar B.V. (formerly Antin Infrastructure Services Luxembourg S.À.R.L. and Anti",
                    "Sabin.family.134243.0": "MDC, Inc. v. United States",
                    "Sabin.family.134374.0": "Ministério Público Federal and Instituto Preservar v. Shell Brasil Petróleo Ltda.",
                    "Sabin.family.89543.0": "MPMT v. Joel Rubin (Deforestation in Nova Maringá, Mato Grosso)",
                    "Sabin.family.134149.0": "MPRO vs Marli Matos de Oliveira and others (Autonomous climate damage and illegal deforestation in Machadinho do Oeste)",
                    "Sabin.family.18240.0": "Municipality of Bayamón v. Exxon Mobil Corp.",
                    "Sabin.family.126721.0": "Natland Investment Group N.V., Capamera Limited, G.I.H.G. Limited and Radiance Energy Holding S.À.R.L. v. The Czech Republic",
                    "Sabin.family.17980.0": "Platkin v. Exxon Mobil Corp.",
                    "Sabin.family.54799.0": "Shell plc v. City & County of Honolulu",
                    "Sabin.family.30286.0": "Shoalwater Bay Indian Tribe v. Exxon Mobil Corp.",
                    "Sabin.family.127121.0": "Suncor Energy (U.S.A.) Inc. v. County Commissioners of Boulder County",
                    "Sabin.family.84956.0": "Town of Carrboro v. Duke Energy Corp.",
                    "Sabin.family.8850.0": "Von Oeyen v. Southern California Edison Co.",
                },
                one={
                    "Sabin.family.20663.0": "Instituto Preservar, AGAPAN and Núcleo Amigos da Terra vs. Federal Union and others (Climate emergency in Rio Grande do Sul state)",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="congressional review act",
    inputs=request("congressional review act"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.133424.0": "California v. EPA",
                    "Sabin.family.134545.0": "California v. EPA",
                    "Sabin.family.121513.0": "California v. United States",
                    "Sabin.family.132146.0": "California v. United States",
                    "Sabin.family.126999.0": "Daimler Truck North America LLC v. California Air Resources Board",
                },
                two={
                    "Sabin.family.12389.0": "California v. Regan",
                    "Sabin.family.131507.0": "Environmental Defense Fund v. Zeldin",
                    "Sabin.family.72635.0": "North Dakota v. U.S. Department of Interior",
                    "Sabin.family.83142.0": "Oklahoma v. EPA",
                    "Sabin.family.67002.0": "Texas v. EPA",
                    "Sabin.family.132295.0": "Venner v. EPA",
                },
                one={
                    "Sabin.family.133661.0": "Air-Conditioning, Heating, & Refrigeration Institute v. EPA",
                    "Sabin.family.5006.0": "Allegheny Defense Project v. Federal Energy Regulatory Commission",
                    "Sabin.family.133667.0": "ALTA Refrigeration, Inc. v. EPA",
                    "Sabin.family.9440.0": "American Lung Association v. EPA",
                    "Sabin.family.4081.0": "American Petroleum Institute v. EPA",
                    "Sabin.family.132283.0": "American Public Health Association v. EPA",
                    "Sabin.family.13098.0": "California Communities Against Toxics v. EPA",
                    "Sabin.family.6886.0": "California v. EPA",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.6936.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.133120.0": "Environmental Defense Fund v. Zeldin",
                    "Sabin.family.15225.0": "Heating, Air-Conditioning, & Refrigeration Distributors International v. EPA",
                    "Sabin.family.66970.0": "Iowa v. Securities & Exchange Commission",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.66981.0": "Liberty Energy, Inc. v. Securities & Exchange Commission",
                    "Sabin.family.67012.0": "Louisiana v. Biden",
                    "Sabin.family.133665.0": "Massachusetts v. EPA",
                    "Sabin.family.132584.0": "Massachusetts v. EPA",
                    "Sabin.family.132328.0": "Metropolitan Congregations United for St. Louis v. EPA",
                    "Sabin.family.133663.0": "Natural Resources Defense Council v. EPA",
                    "Sabin.family.89857.0": "North Dakota v. U.S. Department of the Interior",
                    "Sabin.family.7420.0": "Otsego 2000, Inc. v. Federal Energy Regulatory Commission",
                    "Sabin.family.12553.0": "Public Watchdogs v. Southern California Edison Co.",
                    "Sabin.family.9633.0": "Rhode Island v. Shell Oil Products Co.",
                    "Sabin.family.9958.0": "Union of Concerned Scientists v. National Highway Traffic Safety Administration",
                    "Sabin.family.13447.0": "West Virginia v. EPA",
                    "Sabin.family.69.0": "West Virginia v. EPA",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="clean air act (USA)",
    inputs=request(
        query="clean air act",
        labels=["country::USA"],
    ),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.2420.0": "American Electric Power Co. v. Connecticut",
                    "Sabin.family.88717.0": "American Free Enterprise Chamber of Commerce v. Engine Manufacturers Association",
                    "Sabin.family.9440.0": "American Lung Association v. EPA",
                    "Sabin.family.132283.0": "American Public Health Association v. EPA",
                    "Sabin.family.121513.0": "California v. United States",
                    "Sabin.family.3307.0": "Coalition for Responsible Regulation v. EPA",
                    "Sabin.family.3901.0": "Coalition for Responsible Regulation, Inc. v. EPA",
                    "Sabin.family.132250.0": "Coalition for Responsible Regulation, Inc. v. EPA (Endangerment Finding)",
                    "Sabin.family.13163.0": "Environmental Integrity Project v. Wheeler",
                    "Sabin.family.634.0": "Massachusetts v. EPA",
                    "Sabin.family.637.0": "Massachusetts v. EPA",
                    "Sabin.family.627.0": "Massachusetts v. Whitman",
                    "Sabin.family.2347.0": "United States v. Trader Joe’s Co.",
                    "Sabin.family.3895.0": "Utility Air Regulatory Group v. EPA",
                    "Sabin.family.132295.0": "Venner v. EPA",
                    "Sabin.family.13447.0": "West Virginia v. EPA",
                    "Sabin.family.69.0": "West Virginia v. EPA",
                },
                two={
                    "Sabin.family.69296.0": "Air Alliance Houston v. EPA",
                    "Sabin.family.132810.0": "Bay Area Air Quality Management District v. EPA",
                    "Sabin.family.12389.0": "California v. Regan",
                    "Sabin.family.5371.0": "Clean Air Act Notice of Intent to Sue for Failure to Establish Guidelines for Standards of Performance for Methane Emissions from Existing O",
                    "Sabin.family.5313.0": "Clean Air Council v. Pruitt",
                    "Sabin.family.72803.0": "Clean Fuels Alliance America v. EPA",
                    "Sabin.family.126999.0": "Daimler Truck North America LLC v. California Air Resources Board",
                    "Sabin.family.15225.0": "Heating, Air-Conditioning, & Refrigeration Distributors International v. EPA",
                    "Sabin.family.42.0": "Murray Energy Corp. v. Pruitt",
                    "Sabin.family.4290.0": "National Environmental Development Association’s Clean Air Project v. EPA",
                    "Sabin.family.12776.0": "National Environmental Development Association’s Clean Air Project v. EPA",
                    "Sabin.family.445.0": "North Dakota v. EPA",
                    "Sabin.family.16851.0": "Ohio v. EPA",
                    "Sabin.family.9958.0": "Union of Concerned Scientists v. National Highway Traffic Safety Administration",
                    "Sabin.family.9289.0": "Wheelabrator Baltimore, L.P. v. Mayor & City Council of Baltimore",
                },
                one={
                    "Sabin.family.18649.0": "350 Seattle v. Puget Sound Clean Air Agency",
                    "Sabin.family.14572.0": "350 Seattle v. Puget Sound Clean Air Agency",
                    "Sabin.family.91945.0": "Advocates for a Cleaner Tacoma v. Puget Sound Clean Air Agency",
                    "Sabin.family.15239.0": "Advocates for a Cleaner Tacoma v. Puget Sound Clean Air Agency",
                    "Sabin.family.91943.0": "Advocates for a Cleaner Tacoma v. Puget Sound Clean Air Agency",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="clean air act (no filters)",
    inputs=request("clean air act"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.2420.0": "American Electric Power Co. v. Connecticut",
                    "Sabin.family.88717.0": "American Free Enterprise Chamber of Commerce v. Engine Manufacturers Association",
                    "Sabin.family.9440.0": "American Lung Association v. EPA",
                    "Sabin.family.132283.0": "American Public Health Association v. EPA",
                    "Sabin.family.121513.0": "California v. United States",
                    "Sabin.family.3307.0": "Coalition for Responsible Regulation v. EPA",
                    "Sabin.family.3901.0": "Coalition for Responsible Regulation, Inc. v. EPA",
                    "Sabin.family.132250.0": "Coalition for Responsible Regulation, Inc. v. EPA (Endangerment Finding)",
                    "Sabin.family.13163.0": "Environmental Integrity Project v. Wheeler",
                    "Sabin.family.634.0": "Massachusetts v. EPA",
                    "Sabin.family.637.0": "Massachusetts v. EPA",
                    "Sabin.family.132584.0": "Massachusetts v. EPA",
                    "Sabin.family.627.0": "Massachusetts v. Whitman",
                    "Sabin.family.3895.0": "Utility Air Regulatory Group v. EPA",
                    "Sabin.family.132295.0": "Venner v. EPA",
                    "Sabin.family.13447.0": "West Virginia v. EPA",
                    "Sabin.family.69.0": "West Virginia v. EPA",
                },
                two={
                    "Sabin.family.69296.0": "Air Alliance Houston v. EPA",
                    "Sabin.family.132810.0": "Bay Area Air Quality Management District v. EPA",
                    "Sabin.family.12389.0": "California v. Regan",
                    "Sabin.family.5371.0": "Clean Air Act Notice of Intent to Sue for Failure to Establish Guidelines for Standards of Performance for Methane Emissions from Existing O",
                    "Sabin.family.5313.0": "Clean Air Council v. Pruitt",
                    "Sabin.family.72803.0": "Clean Fuels Alliance America v. EPA",
                    "Sabin.family.126999.0": "Daimler Truck North America LLC v. California Air Resources Board",
                    "Sabin.family.15225.0": "Heating, Air-Conditioning, & Refrigeration Distributors International v. EPA",
                    "Sabin.family.42.0": "Murray Energy Corp. v. Pruitt",
                    "Sabin.family.4290.0": "National Environmental Development Association’s Clean Air Project v. EPA",
                    "Sabin.family.12776.0": "National Environmental Development Association’s Clean Air Project v. EPA",
                    "Sabin.family.445.0": "North Dakota v. EPA",
                    "Sabin.family.16851.0": "Ohio v. EPA",
                    "Sabin.family.9958.0": "Union of Concerned Scientists v. National Highway Traffic Safety Administration",
                    "Sabin.family.9289.0": "Wheelabrator Baltimore, L.P. v. Mayor & City Council of Baltimore",
                },
                one={
                    "Sabin.family.18649.0": "350 Seattle v. Puget Sound Clean Air Agency",
                    "Sabin.family.14572.0": "350 Seattle v. Puget Sound Clean Air Agency",
                    "Sabin.family.15239.0": "Advocates for a Cleaner Tacoma v. Puget Sound Clean Air Agency",
                    "Sabin.family.91943.0": "Advocates for a Cleaner Tacoma v. Puget Sound Clean Air Agency",
                    "Sabin.family.91945.0": "Advocates for a Cleaner Tacoma v. Puget Sound Clean Air Agency",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="standing",
    inputs=request("standing"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.7055.0": "Armando Ferrão Carvalho and Others v. The European Parliament and the Council",
                    "Sabin.family.17534.0": "Centre for Oil Pollution Watch (COPW) v. Nigerian National Petroleum Corporation (NNPC)",
                    "Sabin.family.75757.0": "Diamond Alternative Energy, LLC v. EPA",
                    "Sabin.family.23045.0": "Genesis B. v. U.S. Environmental Protection Agency",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.634.0": "Massachusetts v. EPA",
                    "Sabin.family.16386.0": "Missouri v. Biden",
                    "Sabin.family.2480.0": "Native Village of Kivalina v. ExxonMobil Corp.",
                    "Sabin.family.12113.0": "Youth v. Government of Mexico",
                },
                two={
                    "Sabin.family.132205.0": "292 Bedford LLC v. City of New York",
                    "Sabin.family.14250.0": "Allco Renewable Energy Ltd. v. Haaland (Vineyard Wind)",
                    "Sabin.family.134960.0": "Bellows Falls Hydroelectric Project Water Quality Certification",
                    "Sabin.family.17326.0": "Center for Biological Diversity v. U.S. Department of the Interior",
                    "Sabin.family.10466.0": "Citizens’ Committee on the Kobe Coal-Fired Power Plant v. Japan",
                    "Sabin.family.1964.0": "Grocery Manufacturers Association v. EPA",
                    "Sabin.family.21145.0": "Held v. State",
                    "Sabin.family.11089.0": "Held v. State",
                    "Sabin.family.89821.0": "Herbst v. Town of Mamaroneck",
                    "Sabin.family.8986.0": "Indigenous Environmental Network v. Biden",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.14255.0": "Juliana v. United States",
                    "Sabin.family.130610.0": "Juliana Youth v. United States of America (Jóvenes ex Juliana v. Estados Unidos de América)",
                    "Sabin.family.13524.0": "Missouri v. Biden",
                    "Sabin.family.19641.0": "Missouri v. Biden",
                    "Sabin.family.16851.0": "Ohio v. EPA",
                    "Sabin.family.18857.0": "Pruitt v. Biden",
                    "Sabin.family.4619.0": "Public Citizen, Inc. v. Trump",
                    "Sabin.family.1355.0": "Stevenson v. Delaware Department of Natural Resources & Environmental Control",
                    "Sabin.family.99002.0": "United States v. Hawaii",
                    "Sabin.family.89224.0": "West Virginia v. James",
                    "Sabin.family.11897.0": "Wild Virginia v. Council on Environmental Quality",
                },
                one={
                    "Sabin.family.83073.0": "American Sustainable Business Council v. Hancock",
                    "Sabin.family.9748.0": "Bennett v. Montgomery County",
                    "Sabin.family.10326.0": "California Restaurant Association v. City of Berkeley",
                    "Sabin.family.9592.0": "Center for Biological Diversity v. Haaland",
                    "Sabin.family.92383.0": "Center for Biological Diversity v. U.S. Department of the Interior",
                    "Sabin.family.88711.0": "Chamber of Commerce of the United States of America v. Moore",
                    "Sabin.family.127071.0": "Friends of the Earth U.S. v. Export-Import Bank of the United States",
                    "Sabin.family.22749.0": "Montana Environmental Information Center v. Haaland",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.16625.0": "Sierra Club v. City of North Tonawanda",
                    "Sabin.family.20506.0": "Snider v. Biden",
                    "Sabin.family.131124.0": "South East Forest Rescue Inc v Forestry Corp of New South Wales",
                    "Sabin.family.99015.0": "United States v. Vermont",
                    "Sabin.family.18609.0": "Utah v. Micone",
                    "Sabin.family.75861.0": "Young v. EPA",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="right to life",
    inputs=request("right to life"),
    metadata={"intent": "concept_in_docs"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.6520.0": "A Request for an Advisory Opinion from the Inter-American Court of Human Rights Concerning the Interpretation of Article 1(1), 4(1) and 5(1)",
                    "Sabin.family.9128.0": "Daniel Billy and others v Australia (Torres Strait Islanders Petition)",
                    "Sabin.family.15766.0": "Decision T-218/17 of April 19, 2017",
                    "Sabin.family.12109.0": "Duarte Agostinho and Others v. Portugal and 32 Other States",
                    "Sabin.family.2805.0": "Gbemre v. Shell Petroleum Development Company of Nigeria Ltd. and Others",
                    "Sabin.family.131422.0": "In Re: In the matter of “Beat the Heatwave and Climatic Change to Save the Life of Public at Large”",
                    "Sabin.family.10208.0": "Mathur et al. v. His Majesty the King in Right of Ontario",
                    "Sabin.family.19555.0": "Opinion of the National Human Rights Commission on the climate crisis and human rights",
                    "Sabin.family.17541.0": "Plan B.Earth and Others v United Kingdom",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.88737.0": "Reynolds v. Florida Public Service Commission",
                    "Sabin.family.84283.0": "Senior Citizens v. Korea",
                    "Sabin.family.10463.0": "UN Human Rights Committee Views Adopted on Teitiota Communication",
                    "Sabin.family.2823.0": "Urgenda Foundation v. State of the Netherlands",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                },
                two={
                    "Sabin.family.21100.0": "AF (Kiribati) | Teitiota v The Chief Executive of Ministry of Business, Innovation and Employment",
                    "Sabin.family.2807.0": "Ali v. Federation of Pakistan",
                    "Sabin.family.7055.0": "Armando Ferrão Carvalho and Others v. The European Parliament and the Council",
                    "Sabin.family.3585.0": "Association of Swiss Senior Women for Climate Protection v. Federal Department of the Environment Transport, Energy and Communications (DETE",
                    "Sabin.family.132238.0": "Climate Justice Case",
                    "Sabin.family.10960.0": "Do-Hyun Kim et al. v. South Korea",
                    "Sabin.family.67807.0": "Greenpeace Netherlands and 8 citizens of Bonaire v. The Netherlands",
                    "Sabin.family.15547.0": "Greenpeace Nordic and Others v. Norway",
                    "Sabin.family.2809.0": "In re Greenpeace Southeast Asia and Others",
                    "Sabin.family.17996.0": "Indonesian Youths and others v. Indonesia",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.130610.0": "Juliana Youth v. United States of America (Jóvenes ex Juliana v. Estados Unidos de América)",
                    "Sabin.family.126804.0": "Lee and others vs. Legislative Yuan (Constitutional Case)",
                    "Sabin.family.2808.0": "Leghari v. Federation of Pakistan",
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.54797.0": "Min-A Park v. South Korea",
                    "Sabin.family.11817.0": "Neubauer, et al. v. Germany",
                    "Sabin.family.19961.0": "Opinion of the National Human Rights Commission on the Constitutional Complaints on Constitutionality of Carbon Neutrality Act",
                    "Sabin.family.13174.0": "Petition to the Inter-American Commission on Human Rights Seeking to Redress Violations of the Rights of Children in Cité Soleil, Haiti",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.10476.0": "Rights of Indigenous People in Addressing Climate-Forced Displacement",
                    "Sabin.family.9663.0": "Sacchi, et al. v. Argentina, et al.",
                    "Sabin.family.17694.0": "Smith v. Attorney-General",
                    "Sabin.family.15941.0": "Tsama William and Others v. Uganda’s Attorney General and Others",
                    "Sabin.family.16700.0": "Violations of human rights by to Federation of Bosnia Herzegovina (BiH) and China due to coal fired plants in BiH",
                    "Sabin.family.2660.0": "VZW Klimaatzaak v. Kingdom of Belgium & Others",
                    "Sabin.family.54795.0": "Woodpecker et al. v. South Korea",
                    "Sabin.family.11394.0": "Youth Verdict v. Waratah Coal",
                },
                one={
                    "Sabin.family.77928.0": "ADI 7582 (Indigenous Genocide Law)",
                    "Sabin.family.131391.0": "ADPF 1201 (Fires in the Cerrado and Atlantic Forest)",
                    "Sabin.family.10465.0": "Citizens’ Committee on the Kobe Coal-Fired Power Plant v. Kobe Steel Ltd., et al.",
                    "Sabin.family.18792.0": "Declic et al. v. The Romanian Government",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.14255.0": "Juliana v. United States",
                    "Sabin.family.8347.0": "Notre Affaire à Tous and Others v. France",
                    "Sabin.family.12697.0": "PSB et al. v. Brazil (on deforestation and human rights)",
                    "Sabin.family.18416.0": "Request for an Advisory Opinion submitted by the Commission of Small Island States on Climate Change and International Law",
                    "Sabin.family.15754.0": "Sendai Citizens v. Sendai Power Station",
                    "Sabin.family.11822.0": "Trans Mountain Pipeline ULC v. Mivasair",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="shell (Netherlands)",
    inputs=request(
        query="shell",
        labels=["jurisdiction::Netherlands"],
    ),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.133068.0": "Milieudefensie et al. v. Shell plc (No New Oil and Gas Fields Case)",
                },
                two={
                    "Sabin.family.19336.0": "RCC Ruling on Shell “Drive CO2 neutral” 1",
                    "Sabin.family.19334.0": "RCC Ruling on Shell “Drive CO2 neutral” 2",
                    "Sabin.family.19339.0": "RCC – CvB Ruling on Shell “Compensate your emissions”",
                },
                one={
                    "Sabin.family.17244.0": "FossielVrij NL v. KLM",
                    "Sabin.family.67807.0": "Greenpeace Netherlands and 8 citizens of Bonaire v. The Netherlands",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                    "Sabin.family.18261.0": "RWE and Uniper v. the Netherlands (Ministry of Climate and Energy)",
                    "Sabin.family.2823.0": "Urgenda Foundation v. State of the Netherlands",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="shell (NLD)",
    inputs=request(
        query="shell",
        labels=["country::NLD"],
    ),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.8918.0": "Milieudefensie et al. v. Royal Dutch Shell plc.",
                    "Sabin.family.133068.0": "Milieudefensie et al. v. Shell plc (No New Oil and Gas Fields Case)",
                },
                two={
                    "Sabin.family.19336.0": "RCC Ruling on Shell “Drive CO2 neutral” 1",
                    "Sabin.family.19334.0": "RCC Ruling on Shell “Drive CO2 neutral” 2",
                    "Sabin.family.19339.0": "RCC – CvB Ruling on Shell “Compensate your emissions”",
                },
                one={
                    "Sabin.family.17244.0": "FossielVrij NL v. KLM",
                    "Sabin.family.67807.0": "Greenpeace Netherlands and 8 citizens of Bonaire v. The Netherlands",
                    "Sabin.family.67808.0": "Milieudefensie v. ING Group and ING Bank",
                    "Sabin.family.18261.0": "RWE and Uniper v. the Netherlands (Ministry of Climate and Energy)",
                    "Sabin.family.2823.0": "Urgenda Foundation v. State of the Netherlands",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="suncor (US-CO)",
    inputs=request(
        query="suncor",
        labels=["subdivision::US-CO"],
    ),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.9733.0": "Board of County Commissioners of Boulder County v. Suncor Energy (U.S.A.) Inc.",
                    "Sabin.family.7424.0": "Board of County Commissioners of Boulder County v. Suncor Energy (U.S.A.) Inc.",
                    "Sabin.family.6789.0": "Board of County Commissioners of Boulder County v. Suncor Energy (U.S.A.), Inc.",
                    "Sabin.family.75831.0": "County Commissioners of Boulder County v. Suncor Energy USA, Inc.",
                    "Sabin.family.12941.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.16894.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.17395.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.9885.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.127121.0": "Suncor Energy (U.S.A.) Inc. v. County Commissioners of Boulder County",
                },
                two={
                    "Sabin.family.13331.0": "WildEarth Guardians v. Colorado Department of Public Health & Environment",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="european court of human rights",
    inputs=request(
        query="european court of human rights",
        labels=[
            "jurisdiction::European Court of Human Rights",
            "jurisdiction::International Courts & Tribunals",
        ],
    ),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.16314.0": "Carême v. France",
                    "Sabin.family.12109.0": "Duarte Agostinho and Others v. Portugal and 32 Other States",
                    "Sabin.family.131379.0": "Friends of the Earth and Others v. the United Kingdom",
                    "Sabin.family.15547.0": "Greenpeace Nordic and Others v. Norway",
                    "Sabin.family.13412.0": "Müllner v. Austria",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                },
                two={
                    "Sabin.family.135080.0": "Asociacion Instituto Metabody v. Spain",
                    "Sabin.family.16343.0": "De Conto v. Italy and 32 other States",
                    "Sabin.family.17812.0": "Ecodefense & Other NGOs v. Russia",
                    "Sabin.family.131380.0": "Ecodefense and Others v. Russia (Russian Climate Case)",
                    "Sabin.family.18244.0": "Engels and Others v. Germany",
                    "Sabin.family.131570.0": "Fliegenschnee and Others v. Austria",
                    "Sabin.family.17539.0": "Humane Being v. the United Kingdom",
                    "Sabin.family.132597.0": "Klimatická žaloba ČR v. Czech Republic (ECtHR)",
                    "Sabin.family.17541.0": "Plan B.Earth and Others v United Kingdom",
                    "Sabin.family.21608.0": "R(Friends of the Earth Ltd, Mr Kevin Jordan and Mr Doug Paulley) v Secretary of State for Environment, Food & Rural Affairs (challenge to th",
                    "Sabin.family.17410.0": "Soubeste and Others v. Austria and 11 Other States",
                    "Sabin.family.132595.0": "Thalmann and Others v. Switzerland and Slotte and Others v. Switzerland",
                    "Sabin.family.18243.0": "The Norwegian Grandparents’ Climate Campaign and others v. Norway",
                    "Sabin.family.16342.0": "Uricchio v. Italy and 31 other States",
                },
                one={
                    "Sabin.family.6520.0": "A Request for an Advisory Opinion from the Inter-American Court of Human Rights Concerning the Interpretation of Article 1(1), 4(1) and 5(1)",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.18416.0": "Request for an Advisory Opinion submitted by the Commission of Small Island States on Climate Change and International Law",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="suncor (United States)",
    inputs=request(
        query="suncor",
        labels=["jurisdiction::United States"],
    ),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.9733.0": "Board of County Commissioners of Boulder County v. Suncor Energy (U.S.A.) Inc.",
                    "Sabin.family.7424.0": "Board of County Commissioners of Boulder County v. Suncor Energy (U.S.A.) Inc.",
                    "Sabin.family.6789.0": "Board of County Commissioners of Boulder County v. Suncor Energy (U.S.A.), Inc.",
                    "Sabin.family.75831.0": "County Commissioners of Boulder County v. Suncor Energy USA, Inc.",
                    "Sabin.family.12941.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.16894.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.17395.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.9885.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.127121.0": "Suncor Energy (U.S.A.) Inc. v. County Commissioners of Boulder County",
                },
                two={
                    "Sabin.family.13331.0": "WildEarth Guardians v. Colorado Department of Public Health & Environment",
                },
                one={
                    "Sabin.family.13971.0": "Anne Arundel County v. BP p.l.c.",
                    "Sabin.family.18710.0": "Anne Arundel County v. BP p.l.c.",
                    "Sabin.family.18510.0": "BP America Inc. v. Delaware",
                    "Sabin.family.11000.0": "BP p.l.c. v. Mayor & City Council of Baltimore",
                    "Sabin.family.17632.0": "BP p.l.c. v. Mayor & City Council of Baltimore",
                    "Sabin.family.66966.0": "Bucks County v. BP p.l.c.",
                    "Sabin.family.13186.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.13675.0": "City of Annapolis v. BP p.l.c.",
                    "Sabin.family.12144.0": "City of Hoboken v. Exxon Mobil Corp.",
                    "Sabin.family.6107.0": "City of Oakland v. BP p.l.c.",
                    "Sabin.family.14112.0": "Connecticut v. Exxon Mobil Corp.",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.6936.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.18493.0": "District of Columbia v. Exxon Mobil Corp.",
                    "Sabin.family.11933.0": "District of Columbia v. Exxon Mobil Corp.",
                    "Sabin.family.109696.0": "Leon v. Exxon Mobil Corp.",
                    "Sabin.family.13961.0": "Minnesota v. American Petroleum Institute",
                    "Sabin.family.19613.0": "Platkin v. Exxon Mobil Corp.",
                    "Sabin.family.9633.0": "Rhode Island v. Shell Oil Products Co.",
                    "Sabin.family.12224.0": "State v. BP America Inc.",
                    "Sabin.family.14813.0": "Vermont v. Exxon Mobil Corp.",
                    "Sabin.family.89224.0": "West Virginia v. James",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="exxon (European Court of Justice, European Union)",
    inputs=request(
        query="exxon",
        labels=[
            "jurisdiction::European Court of Justice",
            "jurisdiction::European Union",
        ],
    ),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.9443.0": "ExxonMobil v. Germany",
                },
                two={
                    "Sabin.family.2704.0": "Borealis Polyolefine GmbH v. Minister for Land, Forestry, Environment, and Water Management",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="conservation law foundation",
    inputs=request(
        query="conservation law foundation",
        labels=[
            "country::USA",
            "concept::Q638",
        ],
    ),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.14271.0": "Conservation Law Foundation v. Equilon Enterprises LLC",
                    "Sabin.family.1315.0": "Conservation Law Foundation v. ExxonMobil Corp.",
                    "Sabin.family.11587.0": "Conservation Law Foundation v. ExxonMobil Corp.",
                    "Sabin.family.6604.0": "Conservation Law Foundation v. Ross",
                    "Sabin.family.5617.0": "Conservation Law Foundation, Inc. v. Shell Oil Products US",
                },
                two={
                    "Sabin.family.9440.0": "American Lung Association v. EPA",
                    "Sabin.family.2295.0": "Conservation Law Foundation v. Broadrock Gas Services, LLC",
                    "Sabin.family.14874.0": "Conservation Law Foundation v. DATTCO, Inc.",
                    "Sabin.family.83759.0": "Conservation Law Foundation v. Energy Facilities Siting Board",
                    "Sabin.family.4741.0": "Conservation Law Foundation v. EPA",
                    "Sabin.family.11335.0": "Conservation Law Foundation v. EPA",
                    "Sabin.family.68448.0": "Conservation Law Foundation v. Maine Department of Environmental Protection",
                    "Sabin.family.84318.0": "Conservation Law Foundation v. National Highway Traffic Safety Administration",
                    "Sabin.family.14274.0": "Conservation Law Foundation v. Pike Fuels LP",
                    "Sabin.family.83847.0": "Conservation Law Foundation, Inc. v. Moore",
                    "Sabin.family.84978.0": "Conservation Law Foundation, Inc. v. National Grid USA",
                    "Sabin.family.99015.0": "United States v. Vermont",
                    "Sabin.family.69.0": "West Virginia v. EPA",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="totalenergies",
    inputs=request("totalenergies"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.55378.0": "AFIEGO et al. v. Total",
                    "Sabin.family.68903.0": "BLOOM and Others v. TotalEnergies",
                    "Sabin.family.10204.0": "Friends of the Earth et al. v. Total",
                    "Sabin.family.15967.0": "Greenpeace France and Others v. TotalEnergies SE and TotalEnergies Electricité et Gaz France",
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.9313.0": "Notre Affaire à Tous et al. v. TotalEnergies SE",
                },
                two={
                    "Sabin.family.103797.0": "Commonwealth of Puerto Rico v. Exxon Mobil Corp.",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.16904.0": "Delaware v. BP America Inc.",
                    "Sabin.family.19332.0": "Deutsche Umwelthilfe v. TotalEnergies Wärme & Kraftstoff Deutschland GmbH",
                    "Sabin.family.13381.0": "Friends of the Earth et al. v. Prefect of of Bouches-du-Rhône and Total",
                    "Sabin.family.67124.0": "Green Connection NPC and Another v Minister of Forestry, Fisheries and the Environment and Others",
                    "Sabin.family.15117.0": "Greenpeace France v. France",
                    "Sabin.family.21896.0": "Métamorphose vs TotalEnergies",
                    "Sabin.family.15287.0": "Patrick Pouyanné (CEO of TotalEnergies) v. Greenpeace France",
                    "Sabin.family.12224.0": "State v. BP America Inc.",
                    "Sabin.family.72118.0": "TotalEnergies v Greenpeace France (SLAPP case)",
                },
                one={
                    "Sabin.family.127071.0": "Friends of the Earth U.S. v. Export-Import Bank of the United States",
                    "Sabin.family.66981.0": "Liberty Energy, Inc. v. Securities & Exchange Commission",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="african court",
    inputs=request("african court"),
    metadata={"intent": "known_document"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="rwe",
    inputs=request("rwe"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.3648.0": "Luciano Lliuya v. RWE AG",
                    "Sabin.family.131898.0": "Pakistan Climate Cost Case",
                    "Sabin.family.18261.0": "RWE and Uniper v. the Netherlands (Ministry of Climate and Energy)",
                    "Sabin.family.13168.0": "RWE v. the Netherlands",
                    "Sabin.family.18262.0": "The Netherlands v. RWE and Uniper (Anti-Arbitration Injunctions)",
                },
                two={
                    "Sabin.family.19180.0": "Climate Activists v. Government of Heinsberg",
                    "Sabin.family.19177.0": "Homeowners v. District Government of Arnsberg",
                    "Sabin.family.132236.0": "Refused application for Craig Y Perthi Solar Farm",
                },
                one={
                    "Sabin.family.18687.0": "Allhoff-Cramer v. Volkswagen AG",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.126888.0": "CSP Equity Investment SARL v. Kingdom of Spain",
                    "Sabin.family.126890.0": "Cube Infrastructure Fund SICAV and others v. Kingdom of Spain",
                    "Sabin.family.2724.0": "EnBW Energie Baden-Württemberg AG v. Commission of the European Communities",
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.21268.0": "IBAMA v. Dirceu Kruger (Illegal deforestation in the Amazon and climate damage)",
                    "Sabin.family.2809.0": "In re Greenpeace Southeast Asia and Others",
                    "Sabin.family.16019.0": "Kaiser, et al. v. Volkswagen AG",
                    "Sabin.family.130612.0": "MACH Energy Australia Pty Ltd v. Denman Aberdeen Muswellbrook Scone Healthy Environment Group Inc",
                    "Sabin.family.10208.0": "Mathur et al. v. His Majesty the King in Right of Ontario",
                    "Sabin.family.134374.0": "Ministério Público Federal and Instituto Preservar v. Shell Brasil Petróleo Ltda.",
                    "Sabin.family.126721.0": "Natland Investment Group N.V., Capamera Limited, G.I.H.G. Limited and Radiance Energy Holding S.À.R.L. v. The Czech Republic",
                    "Sabin.family.134233.0": "New York v. U.S. Department of the Interior",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.30286.0": "Shoalwater Bay Indian Tribe v. Exxon Mobil Corp.",
                    "Sabin.family.10954.0": "Smith v. Fonterra Co-Operative Group Limited",
                    "Sabin.family.127121.0": "Suncor Energy (U.S.A.) Inc. v. County Commissioners of Boulder County",
                    "Sabin.family.13731.0": "The PV Investors v. Spain",
                    "Sabin.family.13745.0": "Uniper v. the Netherlands",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                    "Sabin.family.77616.0": "Youth Climate Case Japan for Tomorrow",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="boulder",
    inputs=request("boulder"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.9733.0": "Board of County Commissioners of Boulder County v. Suncor Energy (U.S.A.) Inc.",
                    "Sabin.family.7424.0": "Board of County Commissioners of Boulder County v. Suncor Energy (U.S.A.) Inc.",
                    "Sabin.family.6789.0": "Board of County Commissioners of Boulder County v. Suncor Energy (U.S.A.), Inc.",
                    "Sabin.family.75831.0": "County Commissioners of Boulder County v. Suncor Energy USA, Inc.",
                    "Sabin.family.12941.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.9885.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.16894.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.17395.0": "Suncor Energy (U.S.A.) Inc. v. Board of County Commissioners of Boulder County",
                    "Sabin.family.127121.0": "Suncor Energy (U.S.A.) Inc. v. County Commissioners of Boulder County",
                },
                two={
                    "Sabin.family.7224.0": "City of Boulder v. Public Service Co. of Colorado",
                    "Sabin.family.3509.0": "Public Service Co. of Colorado v. City of Boulder",
                    "Sabin.family.3514.0": "Public Service Co. of Colorado v. City of Boulder",
                },
                one={
                    "Sabin.family.13971.0": "Anne Arundel County v. BP p.l.c.",
                    "Sabin.family.11000.0": "BP p.l.c. v. Mayor & City Council of Baltimore",
                    "Sabin.family.66966.0": "Bucks County v. BP p.l.c.",
                    "Sabin.family.11077.0": "City & County of Honolulu v. Sunoco LP",
                    "Sabin.family.13675.0": "City of Annapolis v. BP p.l.c.",
                    "Sabin.family.6107.0": "City of Oakland v. BP p.l.c.",
                    "Sabin.family.11297.0": "Competitive Enterprise Institute v. National Highway Traffic Safety Administration",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.8360.0": "Juliana v. United States",
                    "Sabin.family.155.0": "Juliana v. United States",
                    "Sabin.family.109696.0": "Leon v. Exxon Mobil Corp.",
                    "Sabin.family.9388.0": "Mayor & City Council of Baltimore v. BP p.l.c.",
                    "Sabin.family.19613.0": "Platkin v. Exxon Mobil Corp.",
                    "Sabin.family.9633.0": "Rhode Island v. Shell Oil Products Co.",
                    "Sabin.family.99136.0": "Save the Colorado v. Graham",
                    "Sabin.family.8751.0": "Save the Colorado v. Semonite",
                    "Sabin.family.14689.0": "Save the Colorado v. Spellmon",
                    "Sabin.family.99027.0": "State of Hawai’i v. BP p.l.c.",
                    "Sabin.family.12224.0": "State v. BP America Inc.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="eni",
    inputs=request("eni"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.19287.0": "Greenpeace Italy et al. v. ENI S.p.A., the Italian Ministry of Economy and Finance and Cassa Depositi e Prestiti S.p.A.",
                    "Sabin.family.15252.0": "Italian Competition Authority Ruling Eni’s Diesel+ Advertising Campaign",
                    "Sabin.family.15733.0": "Rete Legalità per il Clima (Legality for Climate Network) and others v. ENI",
                },
                two={
                    "Sabin.family.18315.0": "Chevron Corp. v. County of San Mateo",
                    "Sabin.family.12937.0": "Chevron Corp. v. County of San Mateo",
                    "Sabin.family.5408.0": "City of Imperial Beach v. Chevron Corp.",
                    "Sabin.family.6275.0": "City of Richmond v. Chevron Corp.",
                    "Sabin.family.6210.0": "City of Santa Cruz v. Chevron Corp.",
                    "Sabin.family.5405.0": "County of Marin v. Chevron Corp.",
                    "Sabin.family.6936.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.5623.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.6278.0": "County of Santa Cruz v. Chevron Corp.",
                    "Sabin.family.6212.0": "County of Santa Cruz v. Chevron Corp.",
                    "Sabin.family.134413.0": "Greenpeace Italy v. Polytechnic University of Turin and ENI S.p.A.",
                    "Sabin.family.84462.0": "In re Fuel Industry Climate Cases",
                    "Sabin.family.8675.0": "Pacific Coast Federation of Fishermen’s Associations v. Chevron Corp.",
                    "Sabin.family.14177.0": "South Durban Community Environmental Alliance v. Minister of Environment and Others",
                },
                one={
                    "Sabin.family.14016.0": "A Sud et al. v. Italy",
                    "Sabin.family.7461.0": "City of San Francisco v. Exxon Mobil Corp.",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.12633.0": "Exxon Mobil Corp. v. City of San Francisco",
                    "Sabin.family.19974.0": "FARN v. Ministry of the Environment and Sustainable Development",
                    "Sabin.family.15272.0": "Greenpeace Argentina et. al., v. Argentina et. al.",
                    "Sabin.family.2809.0": "In re Greenpeace Southeast Asia and Others",
                    "Sabin.family.18240.0": "Municipality of Bayamón v. Exxon Mobil Corp.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="icj",
    inputs=request("icj"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.9446.0": "Certain Activities Carried Out by Nicaragua in the Border Area (Costa Rica v. Nicaragua)",
                    "Sabin.family.2774.0": "Pulp Mills on the River Uruguay (Argentina v. Uruguay)",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                },
                two={
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.18416.0": "Request for an Advisory Opinion submitted by the Commission of Small Island States on Climate Change and International Law",
                },
                one={
                    "Sabin.family.6520.0": "A Request for an Advisory Opinion from the Inter-American Court of Human Rights Concerning the Interpretation of Article 1(1), 4(1) and 5(1)",
                    "Sabin.family.132626.0": "ADI 7919 (General Law on Environmental Licensing and Law on Special Environmental Licensing)",
                    "Sabin.family.2693.0": "Air Transport Association of America v. Secretary of State for Energy and Climate Change",
                    "Sabin.family.132114.0": "Association of the Tenharim Morogitá Indigenous People (Apitem) vs. Federal Government, IBAMA, FUNAI, and State of Amazonas (Structural disp",
                    "Sabin.family.134079.0": "Aurora v Sweden (Aurora Case)",
                    "Sabin.family.135040.0": "BUND et al. v. Germany (Fossil Fuels, CCS and Gas Power Plants)",
                    "Sabin.family.135078.0": "Client Earth Complaint Concerning Open AI",
                    "Sabin.family.126644.0": "Dykstra et al. v. Saskatchewan Power Corporation et al.",
                    "Sabin.family.131458.0": "Friends of the Irish Environment v. An Coimisiún Pleanála (Herbata Data Centre)",
                    "Sabin.family.67124.0": "Green Connection NPC and Another v Minister of Forestry, Fisheries and the Environment and Others",
                    "Sabin.family.42567.0": "Greenpeace Nordic and Nature & Youth v. Energy Ministry (The North Sea Fields Case)",
                    "Sabin.family.98781.0": "Individual v. Government of Costa Rica",
                    "Sabin.family.134661.0": "INSAPROMA and National Committee for the Fight against Climate Change v. National Energy Commission et al.",
                    "Sabin.family.132696.0": "Instituto Brasileiro de Defesa do Consumidor (IDEC) vs. Gol Linhas Aéreas S/A (Greenwashing in aviation)",
                    "Sabin.family.20663.0": "Instituto Preservar, AGAPAN and Núcleo Amigos da Terra vs. Federal Union and others (Climate emergency in Rio Grande do Sul state)",
                    "Sabin.family.130610.0": "Juliana Youth v. United States of America (Jóvenes ex Juliana v. Estados Unidos de América)",
                    "Sabin.family.10621.0": "Lho’imggin et al. v. Her Majesty the Queen",
                    "Sabin.family.132974.0": "M. Ali Akbar et al. v. Minister of Energy and Mineral Resources of the Republic of Indonesia (Lawsuit against The PLN’s Business Plan 2025–2034)",
                    "Sabin.family.133068.0": "Milieudefensie et al. v. Shell plc (No New Oil and Gas Fields Case)",
                    "Sabin.family.134374.0": "Ministério Público Federal and Instituto Preservar v. Shell Brasil Petróleo Ltda.",
                    "Sabin.family.133943.0": "MPF and MPSP vs. Petrobras and IBAMA (Stage 4 of the Pre-Salt)",
                    "Sabin.family.135032.0": "Notre Affaire a Tous vs. French State (Fair Share Trial)",
                    "Sabin.family.132120.0": "Observatório do Clima e outros vs. IBAMA, Petrobras e União Federal (Revocation of the Operating License for drilling at the mouth of the Am",
                    "Sabin.family.133326.0": "Poelina et al. v Australia (the ‘Hard Truths Case’)",
                    "Sabin.family.134715.0": "R(on the application of The Carbon Reckoning Legal Project Ltd) v Secretary of State for Energy Security and Net Zero",
                    "Sabin.family.132698.0": "RimbaWatch & Ors v Ministry of Domestic Trade ; RimbaWatch & Ors v Ministry of Natural Resources",
                    "Sabin.family.17694.0": "Smith v. Attorney-General",
                    "Sabin.family.134180.0": "Smith, Climate Clinic Aotearoa, National Iwi Chairs Forum Pou Tikanga and Lawyers for Climate Action NZ v New Zealand",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                    "Sabin.family.83554.0": "Whitehaven WS Pty Ltd v Australian Conservation Foundation & Ors",
                    "Sabin.family.77616.0": "Youth Climate Case Japan for Tomorrow",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="total",
    inputs=request("total"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.55378.0": "AFIEGO et al. v. Total",
                    "Sabin.family.68903.0": "BLOOM and Others v. TotalEnergies",
                    "Sabin.family.10204.0": "Friends of the Earth et al. v. Total",
                    "Sabin.family.15967.0": "Greenpeace France and Others v. TotalEnergies SE and TotalEnergies Electricité et Gaz France",
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.9313.0": "Notre Affaire à Tous et al. v. TotalEnergies SE",
                },
                two={
                    "Sabin.family.103797.0": "Commonwealth of Puerto Rico v. Exxon Mobil Corp.",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.19332.0": "Deutsche Umwelthilfe v. TotalEnergies Wärme & Kraftstoff Deutschland GmbH",
                    "Sabin.family.13381.0": "Friends of the Earth et al. v. Prefect of of Bouches-du-Rhône and Total",
                    "Sabin.family.67124.0": "Green Connection NPC and Another v Minister of Forestry, Fisheries and the Environment and Others",
                    "Sabin.family.15117.0": "Greenpeace France v. France",
                    "Sabin.family.21896.0": "Métamorphose vs TotalEnergies",
                    "Sabin.family.15287.0": "Patrick Pouyanné (CEO of TotalEnergies) v. Greenpeace France",
                    "Sabin.family.12224.0": "State v. BP America Inc.",
                    "Sabin.family.72118.0": "TotalEnergies v Greenpeace France (SLAPP case)",
                },
                one={
                    "Sabin.family.127071.0": "Friends of the Earth U.S. v. Export-Import Bank of the United States",
                    "Sabin.family.66981.0": "Liberty Energy, Inc. v. Securities & Exchange Commission",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="clientearth",
    inputs=request("clientearth"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.19318.0": "ClientEarth and Others v. Commission",
                    "Sabin.family.13444.0": "ClientEarth v. Belgian National Bank",
                    "Sabin.family.19188.0": "ClientEarth v. Commission",
                    "Sabin.family.8064.0": "ClientEarth v. Enea",
                    "Sabin.family.13009.0": "ClientEarth v. European Investment Bank",
                    "Sabin.family.19122.0": "ClientEarth v. Financial Conduct Authority (Ithaca Energy plc listing on London Stock Exchange)",
                    "Sabin.family.9721.0": "ClientEarth v. Polska Grupa Energetyczna",
                    "Sabin.family.10487.0": "ClientEarth v. Secretary of State",
                    "Sabin.family.18696.0": "ClientEarth v. Shell’s Board of Directors",
                    "Sabin.family.10257.0": "Complaint against BP in respect of violations of the OECD Guidelines",
                },
                two={
                    "Sabin.family.135078.0": "Client Earth Complaint Concerning Open AI",
                    "Sabin.family.17731.0": "Client Earth v. Washington Gas Light Co.",
                    "Sabin.family.131710.0": "ClientEarth & Collectif Nourrir v. European Commission",
                    "Sabin.family.17780.0": "ClientEarth and Ecologistas en Acción v. Spain",
                    "Sabin.family.17697.0": "ClientEarth and others v. Flemish Region",
                    "Sabin.family.15702.0": "ClientEarth v Poland (on behalf of M.G.)",
                    "Sabin.family.15782.0": "ClientEarth v Poland (on behalf of M.O.)",
                    "Sabin.family.15775.0": "ClientEarth v Poland (on behalf of M.S.)",
                    "Sabin.family.15778.0": "ClientEarth v Poland (on behalf of P.N.)",
                    "Sabin.family.15781.0": "ClientEarth v Poland (on behalf of P.R.)",
                    "Sabin.family.121388.0": "ClientEarth v. BlackRock",
                    "Sabin.family.135137.0": "ClientEarth v. Nestlé Poland",
                    "Sabin.family.135138.0": "ClientEarth v. Poland (on behalf of a resident of Rybnik)",
                    "Sabin.family.72176.0": "ClientEarth vs. Cargill",
                    "Sabin.family.17244.0": "FossielVrij NL v. KLM",
                    "Sabin.family.132628.0": "Friends of the Irish Environment, Friends of the Earth Ireland, and ClientEarth v. Commission for Regulation of Utilities (CRU)",
                    "Sabin.family.15967.0": "Greenpeace France and Others v. TotalEnergies SE and TotalEnergies Electricité et Gaz France",
                    "Sabin.family.17994.0": "PCWP and others v. Glencore",
                    "Sabin.family.22327.0": "R(Friends of the Earth Ltd) v Secretary of State for Energy Security and Net Zero; ClientEarth v SSESNZ; Good Law Project v SSESNZ (challeng",
                },
                one={
                    "Sabin.family.109748.0": "Enea v. Former Board Members and D&O Insurers",
                    "Sabin.family.15547.0": "Greenpeace Nordic and Others v. Norway",
                    "Sabin.family.15609.0": "R (oao Friends of the Earth) v. Secretary of State for Business Energy and Industrial Strategy",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="holcim",
    inputs=request("holcim"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.17478.0": "Asmania et al. vs Holcim",
                    "Sabin.family.75405.0": "ZAD de la Colline, Holcim, Switzerland",
                },
                two={
                    "Sabin.family.2809.0": "In re Greenpeace Southeast Asia and Others",
                },
                one={
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.2813.0": "In re Electra de Viesgo Distribución S.L., Judgment No. 6846/2009 of July 15, 2009",
                    "Sabin.family.2814.0": "In re Unión Fenosa Generación, S.A., Judgment No. 6903/2008 of Sept. 30, 2008",
                    "Sabin.family.89106.0": "Koch Industries, Inc. and Koch Supply & Trading, LP",
                    "Sabin.family.2745.0": "Lafarge Cement S.A. v Commission of the European Communities",
                    "Sabin.family.130612.0": "MACH Energy Australia Pty Ltd v. Denman Aberdeen Muswellbrook Scone Healthy Environment Group Inc",
                    "Sabin.family.134374.0": "Ministério Público Federal and Instituto Preservar v. Shell Brasil Petróleo Ltda.",
                    "Sabin.family.14765.0": "Pabai Pabai and Guy Paul Kabai v. Commonwealth of Australia",
                    "Sabin.family.99025.0": "Request for an advisory opinion on the human rights obligations of African states in addressing the climate crisis",
                    "Sabin.family.18528.0": "Request for an advisory opinion on the scope of the state obligations for responding to the climate emergency",
                    "Sabin.family.9860.0": "Schaefer Kalk GmbH & Co. KG v. Germany",
                    "Sabin.family.127121.0": "Suncor Energy (U.S.A.) Inc. v. County Commissioners of Boulder County",
                    "Sabin.family.133581.0": "Voters Taking Action on Climate Change v British Columbia",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="exxon (no filters)",
    inputs=request("exxon"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.9961.0": "Commonwealth v. Exxon Mobil Corp.",
                    "Sabin.family.16808.0": "Commonwealth v. Exxon Mobil Corp.",
                    "Sabin.family.1315.0": "Conservation Law Foundation v. ExxonMobil Corp.",
                    "Sabin.family.42873.0": "Exxon Mobil Corp. v. Arjuna Capital, LLC",
                    "Sabin.family.15091.0": "Exxon Mobil Corp. v. Commonwealth",
                    "Sabin.family.7722.0": "Exxon Mobil Corp. v. Healey",
                    "Sabin.family.16862.0": "Exxon Mobil Corp. v. Santa Barbara County Board of Supervisors",
                    "Sabin.family.2399.0": "Exxon Mobil Corp. v. Schneiderman",
                    "Sabin.family.10213.0": "Massachusetts v. Exxon Mobil Corp.",
                    "Sabin.family.2479.0": "Native Village of Kivalina v. ExxonMobil Corp.",
                    "Sabin.family.8045.0": "People of the State of New York v. Exxon Mobil Corp.",
                    "Sabin.family.88893.0": "People v. Exxon Mobil Corp.",
                    "Sabin.family.19613.0": "Platkin v. Exxon Mobil Corp.",
                    "Sabin.family.3785.0": "Ramirez v. Exxon Mobil Corp.",
                },
                two={
                    "Sabin.family.7461.0": "City of San Francisco v. Exxon Mobil Corp.",
                    "Sabin.family.14112.0": "Connecticut v. Exxon Mobil Corp.",
                    "Sabin.family.12835.0": "Connecticut v. Exxon Mobil Corp.",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.12633.0": "Exxon Mobil Corp. v. City of San Francisco",
                    "Sabin.family.7238.0": "Exxon Mobil Corp. v. Healey",
                    "Sabin.family.134295.0": "Exxon Mobil Corp. v. Massachusetts Department of Environmental Protection",
                    "Sabin.family.5186.0": "Exxon Mobil Corp. v. Schneiderman",
                    "Sabin.family.1302.0": "Exxon Mobil Corp. v. Walker",
                    "Sabin.family.1304.0": "Exxon Mobil Corp. v. Walker",
                    "Sabin.family.85157.0": "ExxonMobil Petroleum & Chemical BV v Kingdom of the Netherlands",
                    "Sabin.family.9443.0": "ExxonMobil v. Germany",
                    "Sabin.family.3782.0": "Fentress v. Exxon Mobil Corp.",
                    "Sabin.family.6444.0": "In re Exxon Mobil Corp.",
                    "Sabin.family.13416.0": "In re Exxon Mobil Corp.",
                    "Sabin.family.9252.0": "In re Exxon Mobil Corp. Derivative Litigation",
                    "Sabin.family.131516.0": "Kennedy v. Exxon Mobil Corp.",
                    "Sabin.family.109696.0": "Leon v. Exxon Mobil Corp.",
                    "Sabin.family.18240.0": "Municipality of Bayamón v. Exxon Mobil Corp.",
                    "Sabin.family.133194.0": "Municipality of San Juan v. Exxon Mobil Corp.",
                    "Sabin.family.83850.0": "People v. Exxon Mobil Corp.",
                    "Sabin.family.21009.0": "People v. Exxon Mobil Corp.",
                    "Sabin.family.17980.0": "Platkin v. Exxon Mobil Corp.",
                    "Sabin.family.12230.0": "State v. Exxon Mobil Corp.",
                    "Sabin.family.12632.0": "Thomas v. EPA",
                    "Sabin.family.14517.0": "Vermont v. Exxon Mobil Corp.",
                    "Sabin.family.14813.0": "Vermont v. Exxon Mobil Corp.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="bnp paribas",
    inputs=request("bnp paribas"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.19040.0": "Comissão Pastoral da Terra and Notre Affaire à Tous v. BNP Paribas",
                    "Sabin.family.18777.0": "Notre Affaire à Tous Les Amis de la Terre, and Oxfam France v. BNP Paribas",
                },
                two={
                    "Sabin.family.22661.0": "Communications to Saudi Arabia, Japan, France, USA, and the UK, and 13 financial institutions concerning Saudi Aramco’s business activities",
                    "Sabin.family.8836.0": "York County v. Rambo",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="notre affaire",
    inputs=request("notre affaire"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.135032.0": "Notre Affaire a Tous vs. French State (Fair Share Trial)",
                    "Sabin.family.8347.0": "Notre Affaire à Tous and Others v. France",
                    "Sabin.family.9313.0": "Notre Affaire à Tous et al. v. TotalEnergies SE",
                    "Sabin.family.18777.0": "Notre Affaire à Tous Les Amis de la Terre, and Oxfam France v. BNP Paribas",
                    "Sabin.family.84774.0": "Notre Affaire à Tous v. France",
                    "Sabin.family.131465.0": "The Case of the Century 2025: Greenpeace France, Notre affaire à tous et Oxfam vs France",
                },
                two={
                    "Sabin.family.19040.0": "Comissão Pastoral da Terra and Notre Affaire à Tous v. BNP Paribas",
                    "Sabin.family.13435.0": "Envol Vert et al. v. Casino",
                    "Sabin.family.9901.0": "External Contribution to the French Constitutional Council",
                    "Sabin.family.15967.0": "Greenpeace France and Others v. TotalEnergies SE and TotalEnergies Electricité et Gaz France",
                    "Sabin.family.8929.0": "Municipality of Grande-Synthe v. France",
                    "Sabin.family.18433.0": "Notre Affaire à tous v. FIFA",
                },
                one={
                    "Sabin.family.12109.0": "Duarte Agostinho and Others v. Portugal and 32 Other States",
                    "Sabin.family.121415.0": "Eau de Paris v. Bridge Energies and the Prefect of Seine-et-Marne",
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="greenpeace",
    inputs=request("greenpeace"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.5629.0": "Energy Transfer Equity, L.P. v. Greenpeace International",
                    "Sabin.family.8913.0": "Energy Transfer LP v. Greenpeace International",
                    "Sabin.family.8061.0": "Family Farmers and Greenpeace Germany v. Germany",
                    "Sabin.family.123672.0": "Greenpeace International v. Energy Transfer",
                    "Sabin.family.19287.0": "Greenpeace Italy et al. v. ENI S.p.A., the Italian Ministry of Economy and Finance and Cassa Depositi e Prestiti S.p.A.",
                    "Sabin.family.67807.0": "Greenpeace Netherlands and 8 citizens of Bonaire v. The Netherlands",
                    "Sabin.family.15547.0": "Greenpeace Nordic and Others v. Norway",
                    "Sabin.family.3593.0": "Greenpeace Nordic Ass’n v. Ministry of Petroleum and Energy (People v Arctic Oil)",
                    "Sabin.family.15002.0": "Greenpeace v. Instituto Nacional de Ecología y Cambio Climático and Others",
                    "Sabin.family.18236.0": "Greenpeace v. North Sea Transition Authority",
                    "Sabin.family.14490.0": "Greenpeace, Inc. v. Walmart Inc.",
                    "Sabin.family.2809.0": "In re Greenpeace Southeast Asia and Others",
                    "Sabin.family.2406.0": "Resolute Forest Products, Inc. v. Greenpeace International",
                },
                two={
                    "Sabin.family.92067.0": "AGL Energy Limited v Greenpeace Australia Pacific Limited",
                    "Sabin.family.19317.0": "Greenpeace and Others v. Commission",
                    "Sabin.family.2565.0": "Greenpeace Australia Ltd. v. Redbank Power Co.",
                    "Sabin.family.19064.0": "Greenpeace Canada v. Pathways Alliance",
                    "Sabin.family.16942.0": "Greenpeace Canada v. Shell Canada",
                    "Sabin.family.10733.0": "Greenpeace et al. v. Austria",
                    "Sabin.family.15117.0": "Greenpeace France v. France",
                    "Sabin.family.89975.0": "Greenpeace International v. Gion",
                    "Sabin.family.9869.0": "Greenpeace Luxembourg v. Schneider",
                    "Sabin.family.13004.0": "Greenpeace Netherlands v. State of the Netherlands",
                    "Sabin.family.109633.0": "Greenpeace of New Zealand v Charities Registration Board",
                    "Sabin.family.121509.0": "Greenpeace Romania v. OMV Petrom and Romgaz",
                    "Sabin.family.131374.0": "Greenpeace v. Danish Energy Agency",
                    "Sabin.family.12221.0": "Greenpeace v. Spain I",
                    "Sabin.family.14167.0": "Greenpeace v. Spain II",
                    "Sabin.family.14430.0": "Greenpeace v. United Kingdom",
                    "Sabin.family.14492.0": "Greenpeace, Inc. v. Walmart Inc.",
                    "Sabin.family.17057.0": "ISA, ABRAMPA and Greenpeace v. Brazil",
                    "Sabin.family.131481.0": "JBS vs. Greenpeace and WAP (Inhibition of environmental and climate protests)",
                    "Sabin.family.5962.0": "Resolute Forest Products, Inc. v. Greenpeace International",
                    "Sabin.family.3359.0": "Shell Gulf of Mexico, Inc. v. Greenpeace, Inc.",
                    "Sabin.family.4725.0": "Shell Offshore Inc. v. Greenpeace, Inc.",
                    "Sabin.family.4486.0": "Shell Offshore, Inc. v. Greenpeace, Inc.",
                    "Sabin.family.22364.0": "Shell v. Greenpeace",
                    "Sabin.family.72118.0": "TotalEnergies v Greenpeace France (SLAPP case)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="greenpeace nordic",
    inputs=request("greenpeace nordic"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.103955.0": "Föreningen Greenpeace Norden and Natur og Ungdom v. State of Norway (EFTA Court Advisory Opinion)",
                    "Sabin.family.42567.0": "Greenpeace Nordic and Nature & Youth v. Energy Ministry (The North Sea Fields Case)",
                    "Sabin.family.15547.0": "Greenpeace Nordic and Others v. Norway",
                    "Sabin.family.3593.0": "Greenpeace Nordic Ass’n v. Ministry of Petroleum and Energy (People v Arctic Oil)",
                },
                two={
                    "Sabin.family.18412.0": "Finnish Association for Nature Conservation and Greenpeace v. Finland",
                    "Sabin.family.134425.0": "Greenpeace Finland and the Finnish Union for the Conservation of Nature v. Orpo’s Government",
                    "Sabin.family.131374.0": "Greenpeace v. Danish Energy Agency",
                },
                one={
                    "Sabin.family.83751.0": "Finnish Association for Nature Conservation and others v Finland",
                    "Sabin.family.15272.0": "Greenpeace Argentina et. al., v. Argentina et. al.",
                    "Sabin.family.121509.0": "Greenpeace Romania v. OMV Petrom and Romgaz",
                    "Sabin.family.18236.0": "Greenpeace v. North Sea Transition Authority",
                    "Sabin.family.15115.0": "R (Finch on behalf of the Weald Action Group & Others) v. Surrey County Council (& Others)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="total energies",
    inputs=request("total energies"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.55378.0": "AFIEGO et al. v. Total",
                    "Sabin.family.68903.0": "BLOOM and Others v. TotalEnergies",
                    "Sabin.family.10204.0": "Friends of the Earth et al. v. Total",
                    "Sabin.family.15967.0": "Greenpeace France and Others v. TotalEnergies SE and TotalEnergies Electricité et Gaz France",
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.9313.0": "Notre Affaire à Tous et al. v. TotalEnergies SE",
                },
                two={
                    "Sabin.family.19332.0": "Deutsche Umwelthilfe v. TotalEnergies Wärme & Kraftstoff Deutschland GmbH",
                    "Sabin.family.13381.0": "Friends of the Earth et al. v. Prefect of of Bouches-du-Rhône and Total",
                    "Sabin.family.67124.0": "Green Connection NPC and Another v Minister of Forestry, Fisheries and the Environment and Others",
                    "Sabin.family.21896.0": "Métamorphose vs TotalEnergies",
                    "Sabin.family.15287.0": "Patrick Pouyanné (CEO of TotalEnergies) v. Greenpeace France",
                    "Sabin.family.72118.0": "TotalEnergies v Greenpeace France (SLAPP case)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="chevron",
    inputs=request("chevron"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.13039.0": "Chevron Corp. v. City of Oakland",
                    "Sabin.family.134531.0": "Chevron U.S.A. Inc. v. Newsom",
                    "Sabin.family.127112.0": "City & County of Honolulu v. Chevron Corp.",
                    "Sabin.family.8193.0": "City of New York v. Chevron Corp.",
                    "Sabin.family.6936.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.7287.0": "Rhode Island v. Chevron Corp.",
                },
                two={
                    "Sabin.family.18315.0": "Chevron Corp. v. County of San Mateo",
                    "Sabin.family.12937.0": "Chevron Corp. v. County of San Mateo",
                    "Sabin.family.13675.0": "City of Annapolis v. BP p.l.c.",
                    "Sabin.family.15043.0": "City of Hoboken v. Chevron Corp.",
                    "Sabin.family.5627.0": "City of Imperial Beach v. Chevron Corp.",
                    "Sabin.family.5408.0": "City of Imperial Beach v. Chevron Corp.",
                    "Sabin.family.6275.0": "City of Richmond v. Chevron Corp.",
                    "Sabin.family.6950.0": "City of Richmond v. Chevron Corp.",
                    "Sabin.family.6280.0": "City of Santa Cruz v. Chevron Corp.",
                    "Sabin.family.6210.0": "City of Santa Cruz v. Chevron Corp.",
                    "Sabin.family.5405.0": "County of Marin v. Chevron Corp.",
                    "Sabin.family.5625.0": "County of Marin v. Chevron Corp.",
                    "Sabin.family.13237.0": "County of Maui v. Chevron USA Inc.",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.5401.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.7013.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.5623.0": "County of San Mateo v. Chevron Corp.",
                    "Sabin.family.6212.0": "County of Santa Cruz v. Chevron Corp.",
                    "Sabin.family.7360.0": "County of Santa Cruz v. Chevron Corp.",
                    "Sabin.family.6278.0": "County of Santa Cruz v. Chevron Corp.",
                    "Sabin.family.131513.0": "Herold v. Chevron Corp.",
                    "Sabin.family.84462.0": "In re Fuel Industry Climate Cases",
                    "Sabin.family.30283.0": "Makah Indian Tribe v. Exxon Mobil Corp.",
                    "Sabin.family.42870.0": "Municipality of San Juan v. Exxon Mobil Corp.",
                    "Sabin.family.2479.0": "Native Village of Kivalina v. ExxonMobil Corp.",
                    "Sabin.family.8675.0": "Pacific Coast Federation of Fishermen’s Associations v. Chevron Corp.",
                    "Sabin.family.8189.0": "Pacific Coast Federation of Fishermen’s Associations, Inc. v. Chevron Corp.",
                    "Sabin.family.134692.0": "Raelene Cooper v National Offshore Petroleum Safety and Environmental Management Authority & Chevron Australia Pty Ltd",
                    "Sabin.family.7436.0": "Rhode Island v. Chevron Corp.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="notre affaire à tous",
    inputs=request("notre affaire à tous"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.135032.0": "Notre Affaire a Tous vs. French State (Fair Share Trial)",
                    "Sabin.family.8347.0": "Notre Affaire à Tous and Others v. France",
                    "Sabin.family.9313.0": "Notre Affaire à Tous et al. v. TotalEnergies SE",
                    "Sabin.family.18777.0": "Notre Affaire à Tous Les Amis de la Terre, and Oxfam France v. BNP Paribas",
                    "Sabin.family.84774.0": "Notre Affaire à Tous v. France",
                    "Sabin.family.131465.0": "The Case of the Century 2025: Greenpeace France, Notre affaire à tous et Oxfam vs France",
                },
                two={
                    "Sabin.family.19040.0": "Comissão Pastoral da Terra and Notre Affaire à Tous v. BNP Paribas",
                    "Sabin.family.13435.0": "Envol Vert et al. v. Casino",
                    "Sabin.family.9901.0": "External Contribution to the French Constitutional Council",
                    "Sabin.family.15967.0": "Greenpeace France and Others v. TotalEnergies SE and TotalEnergies Electricité et Gaz France",
                    "Sabin.family.8929.0": "Municipality of Grande-Synthe v. France",
                    "Sabin.family.18433.0": "Notre Affaire à tous v. FIFA",
                },
                one={
                    "Sabin.family.12109.0": "Duarte Agostinho and Others v. Portugal and 32 Other States",
                    "Sabin.family.121415.0": "Eau de Paris v. Bridge Energies and the Prefect of Seine-et-Marne",
                    "Sabin.family.54998.0": "Hugues Falys, FIAN, Greenpeace, Ligue des droits humains v. TotalEnergies (The Farmer Case)",
                    "Sabin.family.18913.0": "Request for an advisory opinion on the obligations of States with respect to climate change",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name='"beiersdorf"',
    inputs=request(
        query='"beiersdorf"',
        labels=[
            "country::DEU",
            "country::IND",
        ],
    ),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.84852.0": "Deutsche Umwelthilfe v. Beiersdorf AG",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="secretary of state for the home department",
    inputs=request("secretary of state for the home department"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.133159.0": "FA v. the Secretary of State for the Home Department (SSHD)",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="exxonmobil",
    inputs=request("exxonmobil"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.9961.0": "Commonwealth v. Exxon Mobil Corp.",
                    "Sabin.family.1315.0": "Conservation Law Foundation v. ExxonMobil Corp.",
                    "Sabin.family.42873.0": "Exxon Mobil Corp. v. Arjuna Capital, LLC",
                    "Sabin.family.15091.0": "Exxon Mobil Corp. v. Commonwealth",
                    "Sabin.family.7722.0": "Exxon Mobil Corp. v. Healey",
                    "Sabin.family.5530.0": "Exxon Mobil Corp. v. Office of the Attorney General",
                    "Sabin.family.5528.0": "Exxon Mobil Corp. v. Office of the Attorney General",
                    "Sabin.family.2399.0": "Exxon Mobil Corp. v. Schneiderman",
                    "Sabin.family.6444.0": "In re Exxon Mobil Corp.",
                    "Sabin.family.10213.0": "Massachusetts v. Exxon Mobil Corp.",
                    "Sabin.family.2479.0": "Native Village of Kivalina v. ExxonMobil Corp.",
                    "Sabin.family.3133.0": "New York Attorney General Investigation of ExxonMobil",
                    "Sabin.family.8045.0": "People of the State of New York v. Exxon Mobil Corp.",
                    "Sabin.family.83850.0": "People v. Exxon Mobil Corp.",
                    "Sabin.family.88893.0": "People v. Exxon Mobil Corp.",
                    "Sabin.family.3785.0": "Ramirez v. Exxon Mobil Corp.",
                },
                two={
                    "Sabin.family.11931.0": "Beyond Pesticides v. Exxon Mobil Corp.",
                    "Sabin.family.9246.0": "City of Birmingham Relief & Retirement System v. ExxonMobil Corp.",
                    "Sabin.family.13492.0": "City of New York v. Exxon Mobil Corp.",
                    "Sabin.family.7461.0": "City of San Francisco v. Exxon Mobil Corp.",
                    "Sabin.family.14112.0": "Connecticut v. Exxon Mobil Corp.",
                    "Sabin.family.11587.0": "Conservation Law Foundation v. ExxonMobil Corp.",
                    "Sabin.family.19585.0": "County of Multnomah v. Exxon Mobil Corp.",
                    "Sabin.family.7238.0": "Exxon Mobil Corp. v. Healey",
                    "Sabin.family.130986.0": "Exxon Mobil Corp. v. Sanchez",
                    "Sabin.family.5186.0": "Exxon Mobil Corp. v. Schneiderman",
                    "Sabin.family.85157.0": "ExxonMobil Petroleum & Chemical BV v Kingdom of the Netherlands",
                    "Sabin.family.9443.0": "ExxonMobil v. Germany",
                    "Sabin.family.4234.0": "In re Civil Investigative Demand No. 2016-EPD-36",
                    "Sabin.family.109696.0": "Leon v. Exxon Mobil Corp.",
                    "Sabin.family.2480.0": "Native Village of Kivalina v. ExxonMobil Corp.",
                    "Sabin.family.2481.0": "Native Village of Kivalina v. ExxonMobil Corp.",
                    "Sabin.family.3802.0": "People v. PricewaterhouseCoopers LLP",
                    "Sabin.family.30286.0": "Shoalwater Bay Indian Tribe v. Exxon Mobil Corp.",
                    "Sabin.family.83853.0": "Sierra Club v. ExxonMobil Corp.",
                    "Sabin.family.12230.0": "State v. Exxon Mobil Corp.",
                    "Sabin.family.1274.0": "United States Virgin Islands Office of the Attorney General v. ExxonMobil Corp.",
                },
            ),
        ),
    ],
)

dataset.add_case(
    name="echr",
    inputs=request("echr"),
    metadata={"intent": "actor"},
    evaluators=[
        NDCG(
            judgments=Judgments(
                three={
                    "Sabin.family.16314.0": "Carême v. France",
                    "Sabin.family.12109.0": "Duarte Agostinho and Others v. Portugal and 32 Other States",
                    "Sabin.family.15547.0": "Greenpeace Nordic and Others v. Norway",
                    "Sabin.family.13412.0": "Müllner v. Austria",
                    "Sabin.family.15540.0": "Verein KlimaSeniorinnen Schweiz and Others v. Switzerland",
                },
                two={
                    "Sabin.family.135080.0": "Asociacion Instituto Metabody v. Spain",
                    "Sabin.family.3585.0": "Association of Swiss Senior Women for Climate Protection v. Federal Department of the Environment Transport, Energy and Communications (DETE",
                    "Sabin.family.16343.0": "De Conto v. Italy and 32 other States",
                    "Sabin.family.17812.0": "Ecodefense & Other NGOs v. Russia",
                    "Sabin.family.131380.0": "Ecodefense and Others v. Russia (Russian Climate Case)",
                    "Sabin.family.18244.0": "Engels and Others v. Germany",
                    "Sabin.family.131570.0": "Fliegenschnee and Others v. Austria",
                    "Sabin.family.131379.0": "Friends of the Earth and Others v. the United Kingdom",
                    "Sabin.family.17539.0": "Humane Being v. the United Kingdom",
                    "Sabin.family.13440.0": "Klimatická žaloba ČR v. Czech Republic",
                    "Sabin.family.132597.0": "Klimatická žaloba ČR v. Czech Republic (ECtHR)",
                    "Sabin.family.17541.0": "Plan B.Earth and Others v United Kingdom",
                    "Sabin.family.21608.0": "R(Friends of the Earth Ltd, Mr Kevin Jordan and Mr Doug Paulley) v Secretary of State for Environment, Food & Rural Affairs (challenge to th",
                    "Sabin.family.17410.0": "Soubeste and Others v. Austria and 11 Other States",
                    "Sabin.family.132595.0": "Thalmann and Others v. Switzerland and Slotte and Others v. Switzerland",
                    "Sabin.family.18243.0": "The Norwegian Grandparents’ Climate Campaign and others v. Norway",
                    "Sabin.family.16342.0": "Uricchio v. Italy and 31 other States",
                },
                one={
                    "Sabin.family.75398.0": "Breakfree action “End fossil finance build just transition” in Geneva, Switzerland",
                    "Sabin.family.9906.0": "R v Roberts",
                },
            ),
        ),
    ],
)
