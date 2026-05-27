from automacao_certificados.selenium_automations.application.workflow.factories import PalmeiraDosIndiosWorkflowFactory

workflow = PalmeiraDosIndiosWorkflowFactory().get_workflow()
print(workflow.run(cnpj="07135719000189"))
