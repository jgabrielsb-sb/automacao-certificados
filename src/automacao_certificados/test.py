from automacao_certificados.selenium_automations.application.workflow.factories import AtalaiaWorkflowFactory

workflow = AtalaiaWorkflowFactory().get_workflow()
print(workflow.run(cnpj="16682715000101"))
   