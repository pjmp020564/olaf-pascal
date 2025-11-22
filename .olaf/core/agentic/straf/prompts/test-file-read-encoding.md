# Test STRAF File Reading

Read the French translation file and verify the encoding is correct.

**Task**: Read the file `.olaf/work/staging/document-french.md` and display the first few lines to verify French accented characters are read correctly.

Use the `file_read` tool with mode="view" to read the file.

## Expected Characters
The file should contain French words with accents like:
- système
- conçu
- améliorer  
- compétences
- réutilisable

If you see these characters correctly, the encoding is working!
