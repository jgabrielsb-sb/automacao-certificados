from automacao_certificados.selenium_automations.application.workflow.factories import SalvadorWorkflowFactory

import time


workflow = SalvadorWorkflowFactory().get_workflow()
print(workflow.run(cnpj="05144757000172"))
   