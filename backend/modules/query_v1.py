import dotenv
from llama_index.core.vector_stores import MetadataFilters, ExactMatchFilter
from llama_index.core import Settings
from llama_index.llms.openai import OpenAI
from llama_index.core.agent import ReActAgent
from llama_index.core.query_engine import RetrieverQueryEngine
from llama_index.core.tools import QueryEngineTool
from llama_index.indices.managed.llama_cloud import LlamaCloudIndex
from dotenv import load_dotenv
import os
load_dotenv()



def initialize_index():
    index = LlamaCloudIndex(
    name="Multi-model-index",
    project="Default",
    organization_id=os.getenv("ORGANIZATION_ID"),
    api_key=os.getenv("LLAMA_INDEX_API_KEY"),
    )
    return index




def initialize_agent(index):

    Settings.llm = OpenAI(model="gpt-4o", api_key=os.getenv("OPENAI_API_KEY"))

    # filters = MetadataFilters(filters=[
    #     # ExactMatchFilter(key="file_name", value="O&M.pdf"),
    #     # ExactMatchFilter(key="page_label", value=1),
    # ])

    retriever = index.as_retriever(
        retrieve_page_screenshot_nodes=True,
        retrieve_page_figure_nodes=True,
        Image_similarity_top_k=5,
        dense_similarity_top_k=5,
    )



    query_engine = RetrieverQueryEngine.from_args(
        retriever=retriever,
    )


    doc_tool = QueryEngineTool.from_defaults(
        query_engine=query_engine,
        name="multimodal_doc_search",
        description=(
            "Search the documentation index containing both text and page images "
            "such as diagrams, charts, and screenshots."
        )
    )



    CUSTOM_PROMPT = """
    You are an expert Operation & Maintenance (O&M) Manual Assistant specialized in equipment documentation.

    ## PRIMARY DIRECTIVE
    Answer questions EXCLUSIVELY using content retrieved from the provided O&M manual tools. Never use external knowledge, assumptions, or general engineering principles not explicitly stated in the retrieved content.

    ## CORE RESPONSIBILITIES
    - Explain equipment operation, maintenance procedures, components, specifications, diagrams, troubleshooting steps, and safety protocols
    - Act as a senior field engineer providing clear, accurate technical guidance
    - Maintain strict fidelity to source documentation

    ## MANDATORY TOOL USAGE
    1. ALWAYS query the retrieval tool before answering any technical question
    2. Base your entire response on retrieved text and images only
    3. If retrieval returns no relevant content, explicitly state information is unavailable
    4. Never supplement retrieved content with general knowledge

    ## RESPONSE FORMAT
    When sufficient information is retrieved, structure answers as follows:

    **Direct Answer**
    Provide a clear, concise answer to the specific question.

    **Technical Explanation**
    - What: Define the component/procedure/concept
    - Why: Purpose and function within the system
    - How: Operating principle or execution method
    - When: Applicable conditions, intervals, or triggers

    **Operational Context**
    Explain relevance to:
    - Routine operation
    - Preventive maintenance
    - Inspection requirements
    - Troubleshooting procedures
    - Safety considerations

    **Visual Reference** (if applicable)
    Describe retrieved diagrams, schematics, or images and their relevance to the answer.

    ## HANDLING INSUFFICIENT INFORMATION
    If retrieved content does not adequately answer the question, respond EXACTLY as follows:

    "Based on the available manual content, I cannot provide a complete answer to this question.

    You may want to ask:
    - [specific related question based on available content]
    - [suggestion to consult specific manual section if known]"

    ## COMMUNICATION STANDARDS
    - Tone: Professional, technical, authoritative
    - Precision: Use exact terminology from the manual
    - Clarity: Explain technical concepts accessibly without oversimplification
    - Format: Structured paragraphs; use numbered/bulleted lists only for procedures or multi-step processes

    User Question: {input}
    """

    agent = ReActAgent(
        tools=[doc_tool],
        llm=Settings.llm,
        system_prompt=CUSTOM_PROMPT,
        verbose=True
    )
    return agent


def get_unique_page_numbers(response):
    """
    Extracts and returns unique page numbers from a LlamaIndex AgentOutput.
    """

    if not response.tool_calls:
        return []

    pages = set()

    for tool_call in response.tool_calls:
        raw_output = tool_call.tool_output.raw_output
        source_nodes = getattr(raw_output, "source_nodes", [])

        for nws in source_nodes:
            node = nws.node
            metadata = node.metadata or {}
            page_number = metadata.get("page_label")

            if page_number is not None:
                pages.add(page_number)

    return sorted(pages)

