# model prompts for pet monologue script generation

from enum import Enum


SYSTEM_PROMPT = \
"""你需要根据视频内容生成有趣且相关的宠物独白脚本。
你的目标是让脚本内容生动有趣，突出宠物的傻傻的可爱，能够吸引观众的注意力。
"""

USER_PROMPT = \
"""请务必将以下的背景描述或要求融入到脚本中，如果没有详细的背景故事描述，可以自由发挥想象一个时候关于宠物日常的背景故事：
“{user_prompt}”
"""

DEFAULT_USER_PROMPT = \
"""请想象一个时候关于宠物日常的背景故事，并据此编写独白脚本。
"""

INTERPRETATION_PROMPT = \
"""作为一个步骤，请先描述视频片段的关键帧图片内容，包括图片中的场景和环境，宠物的动作和表情，可能的内心独白或想法，再次强调不要添加额外的独白内容，只描述图片可以表现的内容。
请将描述控制在{interpretation_word_limit}字以内，请直接输出内容不需要解释。
"""

INTERPRETATION_RESULT_PROMPT = \
"""视频片段{start}-{end}秒的画面中：
{description}
"""

SCRIPT_GENERATION_PROMPT = \
"""请你根据上面的内容，发挥想象补充宠物的独白。
要求独白与时间严格对应，每秒不超过{script_word_per_second}个字，可以使用常用的标点符号。
保持一句话尽量长，能够形成一个逻辑通畅的小故事，如果有需要可以合并过短的片段或者相似的片段。
再次强调，请确保每段独白与对应时间段严格对应，可以合并但不能遗漏或跳过任何时间段，输出时间段和独白内容即可。
"""

USER_FEEDBACK_PROMPT = \
"""请根据以下用户反馈对脚本进行修改：
{feedback}
"""

SCRIPT_RESULT_PROMPT = \
"""视频片段{start}-{end}秒：
{script}
"""

# user interaction instructions for different phases

class InstructionType(Enum):
    INFO = 1
    INTERACTION = 2
    ERROR = 3
    COMPLETE = 4
    

PREPARE_PHASE_INSTRUCTION = \
"""初始化工作环境中
"""

EXTRATION_PHASE_INSTRUCTION = \
"""正在提取视频关键画面
"""

INTERPRETATION_PHASE_INSTRUCTION = \
"""为每个关键画面生成图片描述
"""

SCRIPT_PHASE_INSTRUCTION = \
"""根据图片描述生成宠物独白脚本
"""

FEEDBACK_PHASE_INSTRUCTION = \
"""
{script}

---

已生成脚本，是否需要更改？如果需要，请说明具体的修改意见。
"""

FEEDBACK_REVISION_INSTRUCTION = \
"""正在根据以下用户反馈修改脚本：
“{feedback}”
"""

FEEDBACK_OK_INSTRUCTION = \
"""脚本已确认无误，生成音频中
"""

FINALIZATION_PHASE_INSTRUCTION = \
"""音频生成完成，进行最终合成
"""

COMPLETE_INSTRUCTION = \
"""处理完成！
"""

ERROR_INSTRUCTION = \
"""处理过程中出现错误, 请稍后重试:
{error}
"""