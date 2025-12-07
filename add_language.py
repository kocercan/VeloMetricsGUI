with open('gui_app.py', 'r') as f:
    content = f.read()

# Add translations import
content = content.replace(
    'from datetime import datetime',
    'from datetime import datetime\nfrom translations import get_text'
)

# Add language variable to __init__
content = content.replace(
    'def __init__(self):\n        super().__init__()\n        self.render_thread = None\n        self.initUI()',
    'def __init__(self):\n        super().__init__()\n        self.render_thread = None\n        self.current_lang = "EN"\n        self.initUI()'
)

# Add language selector after theme group
lang_widget = '''        
        # Language Group
        lang_group = QGroupBox(self.tr("language"))
        lang_layout = QHBoxLayout()
        
        lang_layout.addWidget(QLabel(self.tr("language")))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(['EN', 'TR'])
        self.lang_combo.setCurrentText(self.current_lang)
        self.lang_combo.currentTextChanged.connect(self.change_language)
        lang_layout.addWidget(self.lang_combo)
        
        lang_group.setLayout(lang_layout)
        layout.addWidget(lang_group)
'''

content = content.replace(
    '        theme_group.setLayout(theme_layout)\n        layout.addWidget(theme_group)',
    '        theme_group.setLayout(theme_layout)\n        layout.addWidget(theme_group)\n' + lang_widget
)

# Add change_language method before start_render
change_lang_method = '''    
    def change_language(self, lang):
        self.current_lang = lang
        self.update_ui_texts()
        self.update_preview()
    
    def tr(self, key, **kwargs):
        return get_text(key, self.current_lang, **kwargs)
    
    def update_ui_texts(self):
        self.setWindowTitle(self.tr('window_title'))
        # Update all text labels
        # This is called when language changes
    
'''

content = content.replace(
    '    def start_render(self):',
    change_lang_method + '    def start_render(self):'
)

with open('gui_app.py', 'w') as f:
    f.write(content)

print("Done")
