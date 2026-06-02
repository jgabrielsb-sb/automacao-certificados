from automacao_certificados.selenium_automations.application.workflow.factories import (
    SaoSebastiaoWorkflowFactory,
)

workflow = SaoSebastiaoWorkflowFactory().get_workflow()
print(workflow.run(cnpj="67061468000167").download_output_result)
   