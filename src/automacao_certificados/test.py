from automacao_certificados.selenium_automations.application.workflow.factories import CaruaruWorkflowFactory

workflow = CaruaruWorkflowFactory().get_workflow()
print(workflow.run(cnpj="10091536000113"))