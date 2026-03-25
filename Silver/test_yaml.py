import yaml

with open('AI_Employee_Vault/Approved/EMAIL_APPROVAL_TEST_INVOICE.md', 'r', encoding='utf-8') as f:
    content = f.read()
    print(f'File length: {len(content)}')
    end = content.find('---', 3)
    print(f'End of frontmatter at: {end}')
    fm = content[3:end].strip()
    print(f'Frontmatter length: {len(fm)}')
    print(f'First 200 chars: {repr(fm[:200])}')
    try:
        result = yaml.safe_load(fm)
        print(f'Parsed OK: {result}')
        print(f'From: {result.get("from")}')
    except Exception as e:
        print(f'Error: {e}')
