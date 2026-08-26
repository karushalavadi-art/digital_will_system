import re

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the will_preview function's will dictionary
old_text = """                     'executor_name': will['executor_name'] if will else '',
                     'executor_contact': will['executor_contact'] if will else '',"""

new_text = """                     'executor_name': will['executor_name'] if will else '',
                     'executor_phone': will.get('executor_phone', '') if will else '',
                     'executor_email': will.get('executor_email', '') if will else '',
                     'executor_address': will.get('executor_address', '') if will else '',
                     'executor_contact': will['executor_contact'] if will else '',"""

if old_text in content:
    content = content.replace(old_text, new_text)
    with open('app.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Updated successfully')
else:
    print('Pattern not found')
