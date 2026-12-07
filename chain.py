# from langchain.chains import LLMChain
# from langchain.prompts import PromptTemplate
# from langchain.llms import OpenAI
# from langchain.agents import load_tools
# from langchain.agents import initialize_agent
#
# prompt = PromptTemplate(
#     input_variables=["product"],
#     template="为以下产品写一个广告语：{product}",
# )
#
# chain = LLMChain(llm=OpenAI(), prompt=prompt)
# chain.run("智能手机")
#
# llm = OpenAI(temperature=0)
# tools = load_tools(["serpapi", "llm-math"], llm=llm)
# agent = initialize_agent(tools, llm, agent="zero-shot-react-description", verbose=True)
# agent.run("今天北京的天气怎么样？")
