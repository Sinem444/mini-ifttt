import json

def check_condition(incoming_data, trigger_params):
    """
    incoming_data: Tetikleyiciden gelen anlık veri (Örn: 35)
    trigger_params: Veritabanındaki kural parametreleri (JSON string)
    """
    try:
        # JSON string'i sözlüğe çeviriyoruz
        params = json.loads(trigger_params)
        operator = params.get("operator")
        threshold = params.get("value")

        if operator == "gt": # Greater Than (>)
            return float(incoming_data) > float(threshold)
        elif operator == "lt": # Less Than (<)
            return float(incoming_data) < float(threshold)
        elif operator == "eq": # Equal (==)
            return str(incoming_data) == str(threshold)
        
        return False
    except Exception as e:
        print(f"Koşul kontrolünde hata: {e}")
        return False