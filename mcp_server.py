from mcp.server.mcpserver import MCPServer
from pydantic import Field
from mcp.server.mcpserver.prompts import base
from db.database import SessionLocal
from db.crud import get_doc_content, list_doc_names, find_doc
from db.models import Document

mcp = MCPServer("DocumentMCP", log_level="ERROR")
# docs = {
#     "deposition.md": "This deposition covers the testimony of Angela Smith, P.E.",
#     "report.pdf": "The report details the state of a 20m condenser tower.",
#     "financials.docx": "These financials outline the project's budget and expenditures",
#     "outlook.pdf": "This document presents the projected future performance of the system",
#     "plan.md": "The plan outlines the steps for the project's implementation.",
#     "spec.txt": "These specifications define the technical requirements for the equipment"
# }

@mcp.tool(name="Read Docs", description="Read the contents of a document and return it as a string.")
async def read_doc(doc_id: str = Field(description="Read doc of doc_id/doc_name and return its content")) -> str:
    with SessionLocal() as session:
        res = get_doc_content(session, doc_id)
    if res is not None:
        return res
    return "Document not found in DB"

@mcp.tool(
    name="edit_document",
    description="Modify an existing document stored in the database. "
    "Use this tool whenever the user asks to edit, replace, "
    "modify, or update text inside a document. "
    "Requires doc_id, old_str (exact existing text), "
    "and new_str (replacement text)."
)
def edit_document(
    doc_id: str = Field(description="Id of the document that will be edited or the name of the file"),
    old_str: str = Field(description="The text to replace. Must match exactly, including whitespace."),
    new_str: str = Field(description="The new text to insert in place of the old text.")
):
    with SessionLocal() as session:
        doc = session.query(Document).filter((Document.fileId == doc_id) | (Document.fileName == doc_id)).first()

        if doc is None or old_str not in doc.content:
            return "Document not found / Old String does not Match"
        doc.content = doc.content.replace(old_str, new_str, 1)
        session.commit()
        return "Document updated"

@mcp.resource("docs://documents", mime_type="application/json")
async def list_docs() -> list[str]:
    with SessionLocal() as session:
        res = list_doc_names(session)
    return res

@mcp.resource("docs://documents/{doc_id}", mime_type="text/plain")
def get_content(doc_id: str) -> str:
    with SessionLocal() as session:
        doc = find_doc(session, doc_id)
        if doc is None:
            raise ValueError(f"Document '{doc_id}' not found")
        return doc.content

# @mcp.prompt(name="format", description="Convert document into md format")
# def convert(id: str=Field("Id of the document to convert")) -> list[base.Message]:
#     if id not in docs:
#         return [base.UserMessage("Not found in docs")]
#     prompt = f"""
#     Your goal is to reformat a document to be written with markdown syntax.
#
#     The id of the document you need to reformat is:
#     <document_id>
#     {id}
#     </document_id>
#
#     Add in headers, bullet points, tables, etc as necessary. Feel free to add in structure.
#     Use the 'edit_document' tool to edit the document. After the document has been edited, respond with the final version of the doc. Don't explain your changes.
#     """
#     return [base.UserMessage(prompt)]

if __name__ == "__main__":
    mcp.run()

