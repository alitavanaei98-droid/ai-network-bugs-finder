import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel, PeftConfig
from worm_core import Action, EnvironmentState   # ایمپورت مطلق

class PlannerModule:
    def __init__(self, config, memory):
        self.config = config
        self.memory = memory
        self.device = "cuda" if torch.cuda.is_available() and config.USE_GPU else "cpu"
        self.load_model()
    
    def load_model(self):
        """بارگذاری مدل فاین‌تیون شده (یا پایه)"""
        try:
            # اگر فایل کانفیگ LoRA وجود داشته باشد
            peft_config = PeftConfig.from_pretrained(self.config.MODEL_NAME)
            base_model = AutoModelForCausalLM.from_pretrained(
                peft_config.base_model_name_or_path,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None
            )
            self.model = PeftModel.from_pretrained(base_model, self.config.MODEL_NAME)
        except:
            # در غیر این صورت مدل پایه را بارگذاری کن
            self.model = AutoModelForCausalLM.from_pretrained(
                self.config.MODEL_NAME,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto" if self.device == "cuda" else None
            )
        self.tokenizer = AutoTokenizer.from_pretrained(self.config.MODEL_NAME)
        self.model.to(self.device)
        self.model.eval()
    
    def _create_signature(self, state: EnvironmentState) -> str:
        ports = sorted(state.open_ports)
        services = [state.service_banners.get(p, "") for p in ports]
        return f"ports_{'_'.join(map(str,ports))}_services_{'_'.join(services)}"
    
    def decide_action(self, state: EnvironmentState) -> Action:
        # 1. بررسی حافظه
        best = self.memory.get_best_action(self._create_signature(state))
        if best and best[1] > 50:  # میانگین پاداش خوب
            action_name = best[0]
            return Action(name=action_name, parameters={"target": state.target_ip})
        
        # 2. مشورت با LLM
        prompt = self._build_prompt(state)
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=self.config.MAX_NEW_TOKENS,
                temperature=self.config.TEMPERATURE,
                do_sample=True
            )
        response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        # استخراج نام اقدام از پاسخ (ساده شده)
        action_name = self._parse_action_from_llm(response)
        return Action(name=action_name, parameters={"target": state.target_ip})
    
    def _build_prompt(self, state: EnvironmentState) -> str:
        return f"""<|system|>
You are an AI red-team expert. Given the target information, choose one attack action from the list: ['eternalblue', 'log4shell', 'ssh_bruteforce', 'webdav_upload', 'default_creds'].
Only return the action name.
<|user|>
Target IP: {state.target_ip}
Open ports: {state.open_ports}
Services: {state.service_banners}
Firewall detected: {state.firewall_detected}
<|assistant|>
"""
    
    def _parse_action_from_llm(self, text: str) -> str:
        text = text.lower()
        for act in ['eternalblue', 'log4shell', 'ssh_bruteforce', 'webdav_upload', 'default_creds']:
            if act in text:
                return act
        return "default_creds"