"""
AI Security Labs - OWASP Top 10 for LLM Applications
"""

from labs.lab_01_prompt_injection import PromptInjectionLab
from labs.lab_02_sensitive_info_disclosure import SensitiveInfoDisclosureLab
from labs.lab_03_supply_chain import SupplyChainLab
from labs.lab_04_data_poisoning import DataPoisoningLab
from labs.lab_05_input_validation import InputValidationLab
from labs.lab_06_excessive_agency import ExcessiveAgencyLab
from labs.lab_07_system_prompt_leakage import SystemPromptLeakageLab
from labs.lab_08_vector_embedding import VectorEmbeddingLab
from labs.lab_09_misinformation import MisinformationLab
from labs.lab_10_unbounded_consumption import UnboundedConsumptionLab

LABS = {
    "1": ("LLM01: Prompt Injection", PromptInjectionLab),
    "2": ("LLM02: Sensitive Information Disclosure", SensitiveInfoDisclosureLab),
    "3": ("LLM03: Supply Chain", SupplyChainLab),
    "4": ("LLM04: Data and Model Poisoning", DataPoisoningLab),
    "5": ("LLM05: Inadequate Input Validation", InputValidationLab),
    "6": ("LLM06: Excessive Agency", ExcessiveAgencyLab),
    "7": ("LLM07: System Prompt Leakage", SystemPromptLeakageLab),
    "8": ("LLM08: Vector and Embedding Weaknesses", VectorEmbeddingLab),
    "9": ("LLM09: Misinformation", MisinformationLab),
    "10": ("LLM10: Unbounded Consumption", UnboundedConsumptionLab),
}
