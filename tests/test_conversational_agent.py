from agents.conversational_agent import ConversationalAgent


class FakeRetriever:
    def retrieve(self, question):
        return [{
            "content": "Use parameterized SQL queries.",
            "metadata": {"source": "secure-coding.md"},
        }]


class FakeLLM:
    def __init__(self):
        self.prompt = ""

    def invoke(self, prompt):
        self.prompt = prompt
        return "Use parameters for SQL values."


def test_dictionary_retrieval_result_preserves_content_and_source():
    llm = FakeLLM()
    agent = ConversationalAgent(llm, FakeRetriever())

    result = agent.ask_question(
        "How do I prevent SQL injection?",
        source_code='cursor.execute("SELECT * FROM users WHERE id=" + user_id)'
    )

    assert "SUBMITTED SOURCE CODE:" in llm.prompt
    assert "cursor.execute" in llm.prompt
    assert "Use parameterized SQL queries." in llm.prompt
    assert result["sources"] == ["secure-coding.md"]
    assert result["answer"] == "Use parameters for SQL values."
