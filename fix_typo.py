with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix the typo
content = content.replace("data.get('funeral_wishes,'')", "data.get('funeral_wishes','')")

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('Fixed typo')
