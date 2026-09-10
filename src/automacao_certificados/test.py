from automacao_certificados.selenium_automations.application.workflow.factories import (
    FGTSWorkflowFactory,
    SaoSebastiaoWorkflowFactory,
    SalvadorWorkflowFactory,
)

workflow = SalvadorWorkflowFactory().get_workflow()
print(workflow.run(cnpj="67061468000167").download_output_result)
   