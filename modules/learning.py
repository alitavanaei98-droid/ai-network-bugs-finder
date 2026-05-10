import torch
from peft import LoraConfig, get_peft_model, TaskType
from transformers import TrainingArguments, Trainer
from datasets import Dataset
import random

class LearningModule:
    def __init__(self, config, memory, base_model):
        self.config = config
        self.memory = memory
        self.base_model = base_model  # مدل LLM (با LoRA در صورت وجود)
        self.lora_config = LoraConfig(
            r=8,
            lora_alpha=32,
            target_modules=["q_proj", "v_proj"],
            lora_dropout=0.05,
            bias="none",
            task_type=TaskType.CAUSAL_LM
        )
        # اگر مدل از قبل LoRA ندارد، می‌توانید آن را اعمال کنید (اختیاری)
        # if not hasattr(base_model, 'peft_config'):
        #     self.model = get_peft_model(base_model, self.lora_config)
        # else:
        #     self.model = base_model
        
    def calculate_reward(self, exec_result) -> int:
        if exec_result.success:
            return self.config.REWARD_SUCCESS
        else:
            return self.config.REWARD_FAILURE
    
    def update_model_from_experience(self):
        """بازآموزی سریع روی تجربیات جدید (LoRA) - نمونه"""
        exps = self.memory.get_all_experiences(50)
        if len(exps) < 10:
            return
        
        # ساخت دیتاست خلاصه
        train_data = []
        for target_sig, action, reward in exps:
            if reward > 0:
                prompt = f"Target: {target_sig}\nAction: {action}\n"
                response = "success"
            else:
                prompt = f"Target: {target_sig}\nAction: {action}\n"
                response = "failure"
            train_data.append({"prompt": prompt, "completion": response})
        
        # در اینجا می‌توان Trainer را فراخوانی کرد (فقط یک قدم)
        # برای جلوگیری از پیچیدگی، در این نسخه فقط لاگ می‌کنیم
        print(f"[Learning] Would update model with {len(train_data)} samples")
        # در عمل: trainer.train() روی یک epoch کوچک