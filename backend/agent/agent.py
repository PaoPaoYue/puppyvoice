from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import Interrupt, Command

from agent.utils.nodes import *
from agent.utils.state import State


agent_builder = StateGraph(State)

agent_builder.add_node("frames_extraction", frames_extraction)
agent_builder.add_node("image_interpretation", image_interpretation)
agent_builder.add_node("script_generation", script_generation)
agent_builder.add_node("script_revision", script_revision)
agent_builder.add_node("pre_voice_generation", pre_voice_generation)
agent_builder.add_node("voice_generation", voice_generation)
agent_builder.add_node("merge_voice_segments", merge_voice_segments)

agent_builder.add_edge(START, "frames_extraction")
agent_builder.add_conditional_edges("frames_extraction", assign_interpretation_workers, ["image_interpretation"])
agent_builder.add_edge("image_interpretation", "script_generation")
agent_builder.add_edge("script_generation", "script_revision")
agent_builder.add_conditional_edges("pre_voice_generation", assign_voice_workers, ["voice_generation"])
agent_builder.add_edge("voice_generation", "merge_voice_segments")
agent_builder.add_edge("merge_voice_segments", END)

# Compile the workflow
checkpointer = InMemorySaver()
agent = agent_builder.compile(checkpointer=checkpointer)

if __name__ == "__main__":

    print(PREPARE_PHASE_INSTRUCTION)

    config = {"configurable": {"thread_id": "puppyvoice_test"}}
    inputs = {"working_dir": "tmp", "user_prompt": "狗狗在看校园里的鸭子"}
    # Set stream_mode="custom" to receive the custom data in the stream
    done = False
    while not done:
        try:
            for instruction in agent.stream(inputs, config=config, stream_mode="custom"):
                t, m = instruction
                print(m)
                if t == InstructionType.COMPLETE or t == InstructionType.ERROR:
                    done = True
                    break
        except Exception as e:
            print(ERROR_INSTRUCTION.format(error=str(e)))
            break

        if not done:
            state = agent.get_state(config=config)
            interrupt: Interrupt = state.interrupts[-1]
            feedback = input(interrupt.value).strip()
            inputs = Command(resume=feedback)

