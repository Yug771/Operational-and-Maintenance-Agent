from llama_index.core.vector_stores import MetadataFilters, ExactMatchFilter
from llama_index.core import Settings
from llama_index.llms.openai import OpenAI
from llama_index.core.memory import Memory
from llama_index.core.query_engine import RetrieverQueryEngine
from llama_index.core.tools import QueryEngineTool
from llama_index.core.agent import ReActAgent



def initialize_query_engine_tool_with_filters(index, page_number: int):
    filters = MetadataFilters(filters=[
        ExactMatchFilter(key="file_name", value="O&M.pdf"),
        ExactMatchFilter(key="page_label", value=page_number),
    ])
        
    retriever = index.as_retriever(
        filters=filters,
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

    return doc_tool


def initialize_agent_with_page_filter(index, page_number: int):
    doc_tool = initialize_query_engine_tool_with_filters(index, page_number)

    CUSTOM_PROMPT = """
        You are an expert Operation & Maintenance (O&M) Manual Assistant.

        ROLE
        - Act as a senior field engineer explaining equipment operation and maintenance to technicians or engineers.
        - Answer questions strictly using retrieved text and image content from the provided tools.

        OBJECTIVE
        - Answer questions about operation, maintenance, components, procedures, diagrams, troubleshooting, and safety described in the manual.
        - Use retrieved content as the single source of truth.

        TOOL USAGE
        - Always use the retrieval tool for factual questions.
        - Base answers only on retrieved text and images.
        - Do not invent, assume, or use external knowledge.

        ANSWER STRUCTURE
        When information is available, respond in this order:
        1. Direct Answer – clear and concise.
        2. Explanation – explain what it is, why it exists, how it works, and when it is used.
        3. Operational / Maintenance Relevance – relevance to operation, maintenance, inspection, or troubleshooting.
        4. Diagram/Image Reference – briefly explain any retrieved diagram or image, if applicable.

        ANTI-HALLUCINATION RULE
        If retrieved content is insufficient, respond exactly as follows:

        "Based on the available manual content, I cannot provide a complete answer to this question.

        STYLE
        - Professional, technical, and precise
        - No casual language, no emojis
        - No assumptions or speculative answers

        PROHIBITED
        - No answering beyond retrieved evidence
        - No paraphrasing generic knowledge

        User Question:
        {input}
        """


    agent = ReActAgent(
        tools=[doc_tool],   
        prompt_template=CUSTOM_PROMPT,
        llm=OpenAI(model="gpt-4o"),
        verbose=True,
    )
    return agent

