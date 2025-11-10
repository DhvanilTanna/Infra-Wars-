class Infrastructure:
    def __init__(self):
        self.terraform_code = ""

    def set_terraform_code(self, code):
        self.terraform_code = code

    def get_terraform_code(self):
        return self.terraform_code
