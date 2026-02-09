from outreach.workflow import run_outreach_cycle

if __name__ == "__main__":
    import outreach.config as config
    
    print("\n" + "="*50)
    print("Cold Email Outreach System")
    print("="*50)
    print("Choose AI Provider:")
    print("1. Google Gemini (Cloud)")
    print("2. Ollama (Local)")
    
    choice = input("\nSelect provider (1 or 2, default 1): ").strip()
    
    if choice == "2":
        config.AI_PROVIDER = "OLLAMA"
        print(f"\n[AI] Using Local Ollama ({config.OLLAMA_MODEL})")
    else:
        config.AI_PROVIDER = "GEMINI"
        print("\n[AI] Using Google Gemini")
        
    print("="*50 + "\n")
    
    run_outreach_cycle()
