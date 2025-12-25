# Code Map Index

**Project root:** C:\Users\ppaccaud\coderepos\genai.olaf-pascal-clean\.olaf\your-repos\farexpert\desktoptransactions
**Total files:** 274

## JFXDTServices\src\main\java\com\amadeus\farexpert\product\dtservices\AbstractDTTransaction.java (java, 8177 bytes)
- **defs:** class DTProductKeys (L39), field_declaration "com/amadeus/farexpert/product/" (L43), field_declaration "com/amadeus/farexpert/product/dtservices/resources/"; (L47), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L50), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L53), field_declaration BUNDLE_PATH; (L55), field_declaration 0; (L61), constructor_declaration AbstractDTTransaction (L72)
- **imports (14):** com.amadeus.farexpert.fwk.api.Application, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.dtservices.conversation.util.DataEntityAttribute, com.amadeus.farexpert.product.dtservices.facade.DTDataKeys, com.amadeus.farexpert.product.dtservices.facade.DTProductKeys, java.awt.EventQueue, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.UIManager
- **calls (12):** Application, BundleManager, Log, UIManager, aTxn, addActionListener, ex, getISessionInfo, getOfficeId, initNonGraphical, launchNewFlow, theOfficeId

## JFXAMUServices\src\main\java\com\amadeus\farexpert\product\amuservices\AbstractAmuTransaction.java (java, 3238 bytes)
- **defs:** class IAmuServicesKeys (L36), field_declaration "com/amadeus/farexpert/product/" (L42), constructor_declaration AbstractAmuTransaction (L48), method initNonGraphical (L60), method initializeTransaction (L66), method addActionToButton (L88), method launchNewFlow (L112)
- **imports (9):** com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.amuservices.facade.IAmuServicesKeys, com.amadeus.farexpert.product.markupservices.AbstractMarkupTransaction, java.awt.EventQueue, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.UIManager
- **calls (11):** BundleManager, EventQueue, Log, UIManager, aTxn, addActionListener, ex, initNonGraphical, initializeTransaction, launchNewFlow, setSize

## JFXFareFamily\src\main\java\com\amadeus\farexpert\product\farefamily\FareFamilyProduct.java (java, 1029 bytes)
- **defs:** class FareFamilyProduct (L9), field_declaration myTxnInstance; (L12), field_declaration "com/amadeus/farexpert/product/farefamily/resources/"; (L13), method initializeProduct (L16), method getTxnInstance (L23)
- **imports (3):** com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.gui.util.BundleManager, javax.swing.UIManager
- **calls (3):** BundleManager, UIManager, myTxnInstance

## JFXHelpFareFamily\src\main\java\com\amadeus\farexpert\help\farefamily\include.js (javascript, 8589 bytes)
- **defs:** variable_declaration ='defTextColor'; (L3), variable_declaration 'highTextColor'; (L4), variable_declaration ='bgColorToc'; (L5), variable_declaration 'highTextColorIndex'; (L6), variable_declaration 'bgColorIndex'; (L7), variable_declaration 'frameSetImages/book.png'; (L10), variable_declaration 'frameSetImages/page.png'; (L11), variable_declaration 'frameSetImages/openBook.png'; (L12)
- **imports (0):** _none_
- **calls (3):** alert, doHighlight, replace

## JFXHelpFareFamily\src\main\java\com\amadeus\farexpert\help\farefamily\resources.js (javascript, 1594 bytes)
- **defs:** _none_
- **imports (0):** _none_
- **calls (0):** _none_

## JFXMarkupServices\src\main\java\com\amadeus\farexpert\product\markupservices\AbstractMarkupTransaction.java (java, 4043 bytes)
- **defs:** class IMarkupServicesKeys (L43), field_declaration "com/amadeus/farexpert/fwk/gui/plaf/images/icons/"; (L45), field_declaration "com/amadeus/farexpert/help/markup/markupanddistribution_v1.0-generic-en.hs"; (L49), field_declaration "markup"; (L50), field_declaration "com/amadeus/farexpert/product/markupservices/resources/HelpTable.xml"; (L53), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L56), constructor_declaration AbstractMarkupTransaction (L62), method getErrorDataEntityAdapter (L70)
- **imports (10):** com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.markupservices.businessdata.IDataEntityAttribute, com.amadeus.farexpert.product.markupservices.facade.IMarkupServicesKeys, com.amadeus.farexpert.product.markupservices.facade.adapter.AgencyDataElement, javax.swing.ImageIcon, javax.swing.UIManager
- **calls (10):** BundleManager, Log, UIManager, aTxn, exp, getAttribute, getClass, getName, getRefDate, initNonGraphical

## JFXHelpVendor\src\main\java\com\amadeus\farexpert\help\wva\resources.js (javascript, 1594 bytes)
- **defs:** _none_
- **imports (0):** _none_
- **calls (0):** _none_

## JFXHelpVendor\src\main\java\com\amadeus\farexpert\help\wva\include.js (javascript, 8589 bytes)
- **defs:** variable_declaration ='defTextColor'; (L3), variable_declaration 'highTextColor'; (L4), variable_declaration ='bgColorToc'; (L5), variable_declaration 'highTextColorIndex'; (L6), variable_declaration 'bgColorIndex'; (L7), variable_declaration 'frameSetImages/book.png'; (L10), variable_declaration 'frameSetImages/page.png'; (L11), variable_declaration 'frameSetImages/openBook.png'; (L12)
- **imports (0):** _none_
- **calls (3):** alert, doHighlight, replace

## JFXUpv\src\main\java\com\amadeus\farexpert\txn\wfx\FXGuiConfig.java (java, 31608 bytes)
- **defs:** class FXGuiConfig (L41), field_declaration "GuiElement"; (L46), field_declaration "Group"; (L49), field_declaration "GroupElement"; (L50), field_declaration "grouped"; (L53), field_declaration "conditionFieldName"; (L56), field_declaration "conditionFieldValue"; (L58), field_declaration "aggregate"; (L60)
- **imports (25):** com.amadeus.farexpert.gui.general.container.FQPanel, com.amadeus.farexpert.gui.validity.IValueChangedListener, com.amadeus.farexpert.gui.validity.IValueChangedProducer, com.amadeus.farexpert.txn.wfx.gui.component.EnumerationFieldComponent, com.amadeus.farexpert.txn.wfx.gui.component.FQAutoGui, com.amadeus.farexpert.txn.wfx.gui.component.FXGuiFactory, com.amadeus.farexpert.txn.wfx.gui.component.GenericComponent, com.amadeus.farexpert.txn.wfx.gui.component.GroupComponent, com.amadeus.farexpert.txn.wfx.gui.component.GroupElement, com.amadeus.farexpert.txn.wfx.gui.component.OwnerFieldComponent, com.amadeus.farexpert.txn.wfx.xmleditor.XercesUtilities, java.awt.GridBagLayout, java.util.ArrayList, java.util.HashMap, java.util.HashSet, java.util.Iterator, java.util.List, java.util.Map, java.util.Set, java.util.SortedSet, java.util.TreeSet, java.util.Vector, org.w3c.dom.Document, org.w3c.dom.Element, org.w3c.dom.NodeList
- **calls (66):** FXGuiFactory, XercesUtilities, aConfigDocument, aContainer, aRoot, add, addComboxBoxValueChangedListener, allGui, childNode, children, comp, criteria, criterias, defaultStatus, element, elements, equals, getFirstChild, getLength, getNodeValue, group, groupElt, groups, groupsDataForInitRefresh, guiElements, init, initGroupElement, isEmpty, item, listener, loadRootSetup, loadXmlConfig, myComponent, myCriterias, myDisplayNodes, myDocument, myExplorerCriterias, myExplorerDisplayNodes, myGroupComponent, myGroupElementComponent, myMKeyNodes, myModifiableProviderNodes, mySpecificVersionStatus, newGuiItem, nodeName, nodeNames, parent, parentElement, permittedChildren, root, tempArrayList, theComponents, theCurrentComponent, theCurrentGroupComponent, theDisplayContentList, theGuiElement, theHistoryItemElement, theIt, theNewValue, theNode, thePanel, thePathElement, theTextItem, theTextItemList, theTextNodes, xpaths

## JFXUpv\src\main\java\com\amadeus\farexpert\txn\wfx\WfxTransaction.java (java, 21492 bytes)
- **defs:** class WfxDataKeys (L70), field_declaration myOptionsPanel; (L72), field_declaration myFromDbFlowButton; (L74), field_declaration myFromFileFlowButton; (L76), field_declaration myServletURL; (L78), field_declaration "com/amadeus/farexpert/txn/wfx/resources/"; (L80), field_declaration BUNDLE_PATH; (L82), field_declaration "com/amadeus/farexpert/txn/wfx/help/"; (L84)
- **imports (46):** com.amadeus.farexpert.fwk.api.Application, com.amadeus.farexpert.fwk.api.ITransaction, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.IWelcomePage, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.facade.IFacade, com.amadeus.farexpert.fwk.api.window.IWindowContent, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.role.DefaultEncodings, com.amadeus.farexpert.gui.role.IGeoEncodingSource, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.gui.util.ConnectionPopUp2, com.amadeus.farexpert.gui.util.ICallback, com.amadeus.farexpert.txn.wfx.businessdata.XmlRequest, com.amadeus.farexpert.txn.wfx.conversation.WfxConversationManager, com.amadeus.farexpert.txn.wfx.facade.WfxDataKeys, com.amadeus.farexpert.txn.wfx.facade.WfxEditionFacade, com.amadeus.farexpert.txn.wfx.facade.WfxSelectionFacade, com.amadeus.farexpert.txn.wfx.xmleditor.MKeyManager, com.amadeus.farexpert.txn.wfx.xmleditor.routingxtreme.Preferences, com.amadeus.farexpert.txn.wfx.xmleditor.schema.MalformedSchemaException, com.amadeus.farexpert.txn.wfx.xmleditor.schema.SchemaParser, com.amadeus.farexpert.txn.wfx.xmleditor.schema.TypeStorage, java.awt.BorderLayout, java.awt.FlowLayout, java.awt.Font, java.awt.GridBagConstraints, java.awt.GridBagLayout, java.awt.Insets, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.lang.reflect.Constructor, java.net.URL, java.text.SimpleDateFormat, java.util.Date, java.util.List, javax.swing.Box, javax.swing.Icon, javax.swing.JButton, javax.swing.JDialog, javax.swing.JFrame, javax.swing.JLabel, javax.swing.JPanel, javax.swing.SwingConstants, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (69):** Application, Box, BundleManager, Class, DefaultEncodings, JDialog, JFrame, Log, MKeyManager, Preferences, SwingUtilities, TypeStorage, UIManager, WaitingPopUp, WfxConversationManager, WfxTransaction, add, addComponentHelp, addFlow, displayPopUp, e, enableOnAvailability, getClassLoader, getDebugInfo, getFrame, getGeoAirportEncoding, getGeoDefaultEncoding, getIFlowManager, getIHelpManager, getIInstanceLimiter, getName, getResource, getSchemaURL, getServletURL, getTxnCode, getTxnInstance, initializeTransaction, initializeWfxTransaction, isActive, launchFromDBFlow, launchFromFileFlow, launchHelp, myDateFormatter, myFromDbFlowButton, myFromFileFlowButton, myOptionsPanel, mySubTransactionName, myTxnInstance, ourGuiConfig, println, setContentPane, setLayout, setSize, setWelcomePage, setisMKeyFilteringSystemActive, theClassToLoad, theConfig, theConst, theContentPane, theFooter, theGui, theHeader, theLabel, theParser, thePopup, theWorkflow, toUpperCase, url

## JFXWav\src\main\java\com\amadeus\farexpert\txn\wav\WavTransaction.java (java, 6111 bytes)
- **defs:** class IWavKeys (L41), field_declaration Module"; (L48), field_declaration "com/amadeus/farexpert/help/nego/"; (L50), field_declaration "com/amadeus/farexpert/txn/" (L51), field_declaration ourTxnInstance; (L59), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L65), constructor_declaration WavTransaction (L70), method getErrorDataEntityAdapter (L76)
- **imports (14):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.txn.wav.facade.IWavKeys, com.amadeus.farexpert.txn.wav.facade.WavFacade, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.UIManager
- **calls (14):** BundleManager, Log, UIManager, WavTransaction, aWav, addActionListener, addComponentHelp, addFlow, ex, getIFlowManager, initNonGraphical, launchNewFlow, ourTxnInstance, theWorkflow

## JFXWav\src\test\java\TestWav.java (java, 3202 bytes)
- **defs:** class TestWav (L9), field_declaration "FUNC"; (L11), field_declaration "FU"; (L12), field_declaration "TFXP1AD4"; (L13), field_declaration "DEVFQT"; (L14), field_declaration "QUAL"; (L16), field_declaration "FR"; (L17), field_declaration "TNCE1A01AD"; (L18)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWav\src_dev\test\TestWav.java (java, 3199 bytes)
- **defs:** class TestWav (L10), field_declaration "FUNC"; (L12), field_declaration "FU"; (L13), field_declaration "TFXP1AD4"; (L14), field_declaration "DEVFQT"; (L15), field_declaration "QUAL"; (L17), field_declaration "FR"; (L18), field_declaration "TNCE1A01AD"; (L19)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWbt\src\test\java\FakePBCommunicationImpl.java (java, 12102 bytes)
- **defs:** class IPBCommunicationInterface (L52), field_declaration File (L55), field_declaration File (L58), field_declaration myDebugFlag; (L60), field_declaration myTxnCode; (L62), field_declaration myRegistry; (L64), method setFileName (L66), method @Override (L72)
- **imports (29):** com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.conversation.ConversationException, com.amadeus.farexpert.fwk.api.pbuffer.Data.BLDataWithEvol, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayResponse, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, com.amadeus.farexpert.fwk.api.pbuffer.Mkey.MKey, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectResponse, com.amadeus.farexpert.fwk.api.pbuffer.Update, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateRequest, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateResponse, com.amadeus.farexpert.product.rulecondservices.proto.RuleTextTemplate, com.google.protobuf.ExtensionRegistry, java.io.BufferedReader, java.io.BufferedWriter, java.io.DataInputStream, java.io.File, java.io.FileInputStream, java.io.FileNotFoundException, java.io.FileOutputStream, java.io.FileWriter, java.io.IOException, java.io.InputStreamReader, java.util.List
- **calls (47):** DisplayResponse, ExtensionRegistry, Integer, Log, MKey, RuleTextTemplate, SelectResponse, String, UpdateResponse, addMkey, baseTemplateName, br, build, clearExtension, currentItem, discontinue, display, displayRequest, e, evolution, ex, ex1, ex2, existingBT, existingMkey, fakeDisplayResponse, getDeleteFlag, getExtension, getLastModifId, getName, in, out, output, pBufEvol, parseFile, println, selectionBuiler, setDeleteFlag, setExtension, setItemId, setLastModifId, setMkeyStatus, size, toBuilder, updateRequest, updatedMKey, writeTo

## JFXWbt\src\main\java\com\amadeus\farexpert\txn\wbt\WbtTransaction.java (java, 6027 bytes)
- **defs:** class WbtKeys (L44), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L51), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L52), field_declaration "com/amadeus/farexpert/product/templateservices/workflow/resources/Workflow.xml"; (L53), field_declaration myTxnInstance; (L60), constructor_declaration WbtTransaction (L64), method launchNewFlow (L71), method initNonGraphical (L90)
- **imports (14):** com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.txn.wbt.facade.WbtFacade, com.amadeus.farexpert.txn.wbt.facade.WbtKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JLabel, javax.swing.JPanel, javax.swing.UIManager
- **calls (15):** BundleManager, Log, UIManager, WbtTransaction, aTxn, aWelcomePage, addActionListener, addComponentHelp, addFlow, getComponent, initNonGraphical, launchNewFlow, myTxnInstance, setIcon, theWorkflow

## JFXWbt\src\test\java\TestWbt.java (java, 4905 bytes)
- **defs:** class TestWbt (L18), field_declaration "1A"; (L20), field_declaration "USER"; (L22), field_declaration "PWD"; (L23), field_declaration "1A0FRNCERWT"; (L24), field_declaration "1A0FRNCERWT"; (L25), field_declaration "FUNC"; (L27), field_declaration "FU"; (L28)
- **imports (5):** com.amadeus.farexpert.fwk.ApplicationImpl, com.amadeus.farexpert.fwk.api.model.OfficeID, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (11):** ApplicationImpl, OfficeID, ResponseAutomat, TestAPI, equals, equalsIgnoreCase, setFileName, theDatabase, theLogin, thePwd, theTestAPI

## JFXWbt\src_dev\test\FakePBCommunicationImpl.java (java, 12126 bytes)
- **defs:** class IPBCommunicationInterface (L54), field_declaration File (L57), field_declaration File (L60), field_declaration myDebugFlag; (L62), field_declaration myTxnCode; (L64), field_declaration myRegistry; (L66), method setFileName (L68), method @Override (L74)
- **imports (29):** com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.conversation.ConversationException, com.amadeus.farexpert.fwk.api.pbuffer.Data.BLDataWithEvol, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayResponse, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, com.amadeus.farexpert.fwk.api.pbuffer.Mkey.MKey, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectResponse, com.amadeus.farexpert.fwk.api.pbuffer.Update, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateRequest, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateResponse, com.amadeus.farexpert.product.rulecondservices.proto.RuleTextTemplate, com.google.protobuf.ExtensionRegistry, java.io.BufferedReader, java.io.BufferedWriter, java.io.DataInputStream, java.io.File, java.io.FileInputStream, java.io.FileNotFoundException, java.io.FileOutputStream, java.io.FileWriter, java.io.IOException, java.io.InputStreamReader, java.util.List
- **calls (47):** DisplayResponse, ExtensionRegistry, Integer, Log, MKey, RuleTextTemplate, SelectResponse, String, addMkey, baseTemplateName, br, build, clearExtension, currentItem, discontinue, display, displayRequest, e, evolution, ex, ex1, ex2, existingBT, existingMkey, fakeDisplayResponse, getDeleteFlag, getExtension, getLastModifId, getName, in, newBuilder, out, output, pBufEvol, parseFile, println, selectionBuiler, setDeleteFlag, setExtension, setItemId, setLastModifId, setMkeyStatus, size, toBuilder, updateRequest, updatedMKey, writeTo

## JFXWc6\src\main\java\com\amadeus\farexpert\txn\wc6\Wc6Transaction.java (java, 10532 bytes)
- **defs:** class IFlowLauncher (L52), field_declaration "wc6.welcome.maintransactiontitle"; (L59), field_declaration "com/amadeus/farexpert/txn/wc6/resources/"; (L62), field_declaration "com/amadeus/farexpert/txn/wc6/workflow/resources/WorkflowFromWXX.xml"; (L68), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L71), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L74), field_declaration ourTxnInstance; (L84), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L87)
- **imports (22):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.bookingservices.facade.BookingKeys, com.amadeus.farexpert.product.bookingservices.gui.container.BookingCreateFromContainer, com.amadeus.farexpert.product.bookingservices.gui.container.BookingSelectionContainer, com.amadeus.farexpert.txn.wc6.facade.Wc6Facade, com.amadeus.farexpert.txn.wc6.facade.Wc6Keys, com.amadeus.farexpert.txn.wc6.gui.container.Wc6DisplayContainer, com.amadeus.farexpert.txn.wc6.gui.container.Wc6UpdateContainer, java.io.Serializable, javax.swing.JFrame, javax.swing.JPanel, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (18):** BundleManager, Log, SwingUtilities, UIManager, Wc6Transaction, addComponentHelp, addFlow, ex, getClass, getIFlowManager, getName, launchNewFlow, ourTxnInstance, registerTxn, setSize, setVisible, theWorkflow, txn

## JFXWbt\src_dev\test\TestWbt.java (java, 4900 bytes)
- **defs:** class TestWbt (L19), field_declaration "1A"; (L21), field_declaration "USER"; (L23), field_declaration "PWD"; (L24), field_declaration "1A0FRNCERWT"; (L25), field_declaration "1A0FRNCERWT"; (L26), field_declaration "FUNC"; (L28), field_declaration "FU"; (L29)
- **imports (4):** com.amadeus.farexpert.fwk.ApplicationImpl, com.amadeus.farexpert.fwk.api.model.OfficeID, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (11):** ApplicationImpl, OfficeID, ResponseAutomat, TestAPI, equals, equalsIgnoreCase, setFileName, theDatabase, theLogin, thePwd, theTestAPI

## JFXWc6\src\test\java\TestWc6.java (java, 4065 bytes)
- **defs:** class TestWc6 (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCERWT"; (L17), field_declaration "FUNC"; (L19), field_declaration "FR"; (L20), field_declaration "QUAL"; (L22)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWc6\src_dev\test\TestWc6.java (java, 3946 bytes)
- **defs:** class TestWc6 (L13), field_declaration "USER"; (L14), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L14), field_declaration "1A0FRNCERWT"; (L14), field_declaration "FUNC"; (L15), field_declaration "FR"; (L16), field_declaration "QUAL"; (L18)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (4):** ResponseAutomat, TestAPI, equals, theTestAPI

## JFXWcc\src\main\java\com\amadeus\farexpert\txn\wcc\WccTransaction.java (java, 9106 bytes)
- **defs:** class IFlowLauncher (L48), field_declaration "com/amadeus/farexpert/help/nego/"; (L55), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L57), field_declaration "com/amadeus/farexpert/txn/wcc/workflow/resources/"; (L58), field_declaration "com/amadeus/farexpert/product/atcservices/workflow/resources/"; (L59), field_declaration ourTxnInstance; (L66), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L67), constructor_declaration WccTransaction (L72)
- **imports (20):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.txn.wcc.facade.WccFacade, com.amadeus.farexpert.txn.wcc.facade.WccKeys, com.amadeus.farexpert.txn.wcc.gui.container.WccCreateFromContainer, com.amadeus.farexpert.txn.wcc.gui.container.WccPrimaryContainer, com.amadeus.farexpert.txn.wcc.gui.container.WccSelectionContainer, java.io.Serializable, javax.swing.JFrame, javax.swing.JPanel, javax.swing.SwingUtilities, javax.swing.UIManager, javax.swing.WindowConstants
- **calls (18):** BundleManager, Log, SwingUtilities, UIManager, WccTransaction, aTxn, addComponentHelp, addFlow, ex, getClass, getIFlowManager, getName, initNonGraphical, launchNewFlow, ourTxnInstance, setSize, setVisible, theWorkflow

## JFXWcc\src\test\java\TestWcc.java (java, 4065 bytes)
- **defs:** class TestWcc (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCERWT"; (L17), field_declaration "FUNC"; (L19), field_declaration "FR"; (L20), field_declaration "QUAL"; (L22)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWcr\src\main\java\com\amadeus\farexpert\txn\wcr\WcrTransaction.java (java, 9892 bytes)
- **defs:** class IFlowLauncher (L47), field_declaration "wcr"; (L58), field_declaration "com/amadeus/farexpert/product/rulecondservices/workflow/resources/"; (L62), field_declaration "com/amadeus/farexpert/fwk/laf/images/icons/"; (L64), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L67), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L70), field_declaration myTxnInstance; (L79), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L81)
- **imports (24):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.product.rulecondservices.facade.RuleCondServicesKeys, com.amadeus.farexpert.product.ruleservices.facade.RuleKeys, com.amadeus.farexpert.txn.wcr.facade.WcrFacade, com.amadeus.farexpert.txn.wcr.facade.WcrKeys, com.amadeus.farexpert.txn.wcr.gui.container.WcrCreateFromContainer, com.amadeus.farexpert.txn.wcr.gui.container.WcrPrimaryContainer, com.amadeus.farexpert.txn.wcr.gui.container.WcrSelectionContainer, java.awt.Container, java.awt.EventQueue, java.io.Serializable, javax.swing.JFrame, javax.swing.JPanel, javax.swing.UIManager, javax.swing.WindowConstants
- **calls (20):** BundleManager, EventQueue, LocaggProduct, Log, UIManager, WcrTransaction, aTxn, addComponentHelp, addFlow, ex, getClass, getIFlowManager, getName, getOptionsPanel, initNonGraphical, launchNewFlow, myTxnInstance, setSize, setVisible, theWorkflow

## JFXWcc\src_dev\test\TestWcc.java (java, 4082 bytes)
- **defs:** class TestWcc (L14), field_declaration "USER"; (L16), field_declaration "PWD"; (L17), field_declaration "1A0FRNCERWT"; (L18), field_declaration "1A0FRNCERWT"; (L19), field_declaration "FUNC"; (L21), field_declaration "FR"; (L22), field_declaration "QUAL"; (L24)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWcr\src\test\java\TestWcr.java (java, 4036 bytes)
- **defs:** class TestWcr (L11), field_declaration "USER"; (L13), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "FUNC"; (L18), field_declaration "FR"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWcr\src_dev\test\TestWcr.java (java, 4031 bytes)
- **defs:** class TestWcr (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCERWT"; (L17), field_declaration "FUNC"; (L19), field_declaration "FR"; (L20), field_declaration "QUAL"; (L22)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWct\src\test\java\TestWct.java (java, 4014 bytes)
- **defs:** class TestWct (L11), field_declaration "USER"; (L13), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L15), field_declaration "1A0FRNCEDDF"; (L16), field_declaration "FUNC"; (L18), field_declaration "FR"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWct\src\main\java\com\amadeus\farexpert\txn\wct\WctTransaction.java (java, 6089 bytes)
- **defs:** class IFlowLauncher (L42), field_declaration "com/amadeus/farexpert/txn/wct/resources/"; (L47), field_declaration myTxnInstance; (L53), field_declaration 0; (L56), constructor_declaration WctTransaction (L67), method getFictitiousTblNb (L76), method getTxnInstance (L85), method getToday (L90)
- **imports (17):** com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.dtservices.AbstractDTTransaction, com.amadeus.farexpert.product.dtservices.facade.DTDataKeys, com.amadeus.farexpert.product.dtservices.facade.DTProductKeys, com.amadeus.farexpert.product.dtservices.gui.container.NewIdentifierContainer, com.amadeus.farexpert.product.dtservices.gui.container.SearchContainer, com.amadeus.farexpert.txn.wct.facade.WctDataKeys, com.amadeus.farexpert.txn.wct.facade.WctFacade, com.amadeus.farexpert.txn.wct.gui.container.WctPrimaryContainer, java.util.Date, javax.swing.JFrame, javax.swing.JPanel
- **calls (18):** BundleManager, Log, WctTransaction, aTxn, addComponentHelp, addFlow, ex, getClass, getDate, getIFlowManager, getName, getRefDate, initNonGraphical, initializeTransaction, launchNewFlow, myTxnInstance, setVisible, theWorkflow

## JFXWct\src_dev\test\TestWct.java (java, 4009 bytes)
- **defs:** class TestWct (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FR"; (L20), field_declaration "QUAL"; (L22)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWcy\src\main\java\com\amadeus\farexpert\txn\wcy\WcyTransaction.java (java, 10945 bytes)
- **defs:** class IFlowLauncher (L47), field_declaration "wcy.welcome.maintransactiontitle"; (L54), field_declaration "wcy"; (L57), field_declaration "com/amadeus/farexpert/txn/wcy/resources/"; (L60), field_declaration "discontinue.gif"; (L64), field_declaration "contentview.gif"; (L67), field_declaration "discontinue_date.gif"; (L70), field_declaration "dummySpacer.gif"; (L73)
- **imports (19):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.routingservices.facade.RoutingKeys, com.amadeus.farexpert.product.routingservices.gui.container.RoutingCreateFromContainer, com.amadeus.farexpert.product.routingservices.gui.container.RoutingSelectionContainer, com.amadeus.farexpert.txn.wcy.facade.WcyFacade, com.amadeus.farexpert.txn.wcy.facade.WcyKeys, com.amadeus.farexpert.txn.wcy.gui.container.WcyPrimaryContainer, java.io.Serializable, javax.swing.JFrame, javax.swing.JPanel, javax.swing.UIManager
- **calls (16):** BundleManager, Log, UIManager, WcyTransaction, aTxn, addComponentHelp, addFlow, ex, getClass, getIFlowManager, getName, launchNewFlow, myTxnInstance, registerTxn, setVisible, theWorkflow

## JFXWcy\src\test\java\TestWcy.java (java, 4009 bytes)
- **defs:** class TestWcy (L11), field_declaration "USER"; (L13), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L15), field_declaration "1A0FRNCEDDF"; (L16), field_declaration "FUNC"; (L18), field_declaration "FR"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWcy\src_dev\test\TestWcy.java (java, 4004 bytes)
- **defs:** class TestWcy (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FR"; (L20), field_declaration "QUAL"; (L22)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWd6\src\test\java\TestWd6.java (java, 3877 bytes)
- **defs:** class TestWd6 (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FU"; (L20), field_declaration "QUAL"; (L22)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWd6\src\main\java\com\amadeus\farexpert\txn\wd6\Wd6Transaction.java (java, 10275 bytes)
- **defs:** class AbstractStdTransaction (L52), field_declaration "wd6.welcome.maintransactiontitle"; (L59), field_declaration "com/amadeus/farexpert/txn/wd6/resources/"; (L62), field_declaration "com/amadeus/farexpert/product/bookingservices/workflow/resources/bookingservices.xml"; (L68), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L71), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L74), field_declaration ourTxnInstance; (L84), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L87)
- **imports (22):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.bookingservices.facade.BookingKeys, com.amadeus.farexpert.product.bookingservices.gui.container.BookingDisplayContainer, com.amadeus.farexpert.product.bookingservices.gui.container.BookingUpdateContainer, com.amadeus.farexpert.txn.wd6.facade.Wd6Facade, com.amadeus.farexpert.txn.wd6.facade.Wd6Keys, com.amadeus.farexpert.txn.wd6.gui.container.Wd6CreateFromContainer, com.amadeus.farexpert.txn.wd6.gui.container.Wd6SelectionContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JPanel, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (18):** BundleManager, Log, SwingUtilities, UIManager, Wd6Transaction, addComponentHelp, addFlow, getClass, getIFlowManager, getName, getOptionsPanel, launchNewFlow, myStartFlowButton, ourTxnInstance, registerTxn, setSize, theWorkflow, txn

## JFXWda\src\main\java\com\amadeus\farexpert\txn\wda\WdaTransaction.java (java, 7881 bytes)
- **defs:** class AbstractStdTransaction (L46), field_declaration "com/amadeus/farexpert/product/addonservices/workflow/resources/addonservices.xml"; (L53), field_declaration myTxnInstance; (L62), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L63), constructor_declaration WdaTransaction (L67), method getErrorDataEntityAdapter (L72), method launchNewFlow (L80), method initNonGraphical (L109)
- **imports (17):** com.amadeus.farexpert.IValKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.addonservices.facade.AddonKeys, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.txn.wda.facade.WdaFacade, com.amadeus.farexpert.txn.wda.facade.WdaKeys, com.amadeus.farexpert.txn.wda.gui.container.WdaSelectionContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.UIManager
- **calls (12):** BundleManager, LocaggProduct, Log, UIManager, aTxn, addActionListener, addComponentHelp, addFlow, initNonGraphical, launchNewFlow, myTxnInstance, theWorkflow

## JFXWd6\src_dev\test\TestWd6.java (java, 3872 bytes)
- **defs:** class TestWd6 (L13), field_declaration "USER"; (L15), field_declaration "PWD"; (L16), field_declaration "1A0FRNCERWT"; (L17), field_declaration "1A0FRNCEDDF"; (L18), field_declaration "FUNC"; (L20), field_declaration "FU"; (L21), field_declaration "QUAL"; (L23)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWda\src\test\java\TestWda.java (java, 3831 bytes)
- **defs:** class TestWda (L11), field_declaration "USER"; (L13), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L15), field_declaration "1A0FRNCEDDF"; (L16), field_declaration "FUNC"; (L18), field_declaration "FU"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdb\src\main\java\com\amadeus\farexpert\txn\wdb\WdbTransaction.java (java, 6027 bytes)
- **defs:** class WdbKeys (L44), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L51), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L52), field_declaration "com/amadeus/farexpert/product/templateservices/workflow/resources/Workflow.xml"; (L53), field_declaration myTxnInstance; (L60), constructor_declaration WdbTransaction (L64), method launchNewFlow (L71), method initNonGraphical (L90)
- **imports (14):** com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.txn.wdb.facade.WdbFacade, com.amadeus.farexpert.txn.wdb.facade.WdbKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JLabel, javax.swing.JPanel, javax.swing.UIManager
- **calls (15):** BundleManager, Log, UIManager, WdbTransaction, aTxn, aWelcomePage, addActionListener, addComponentHelp, addFlow, getComponent, initNonGraphical, launchNewFlow, myTxnInstance, setIcon, theWorkflow

## JFXWdb\src\test\java\TestWdb.java (java, 4260 bytes)
- **defs:** class TestWdb (L16), field_declaration "1A"; (L18), field_declaration "TNCE1A01AD"; (L21), field_declaration "DEVFQT"; (L23), field_declaration "FUNC"; (L25), field_declaration "FT"; (L27), field_declaration "TNCE1A01AD"; (L30), field_declaration "DEVFQT"; (L31)
- **imports (3):** com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (6):** ResponseAutomat, TestAPI, equals, equalsIgnoreCase, setFileName, theTestAPI

## JFXWdb\src\test\java\FakePBCommunicationImpl.java (java, 11880 bytes)
- **defs:** class IPBCommunicationInterface (L52), field_declaration File (L55), field_declaration File (L58), field_declaration myDebugFlag; (L60), field_declaration myTxnCode; (L62), field_declaration myRegistry; (L64), method setFileName (L66), method @Override (L70)
- **imports (29):** com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.conversation.ConversationException, com.amadeus.farexpert.fwk.api.pbuffer.Data.BLDataWithEvol, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayResponse, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, com.amadeus.farexpert.fwk.api.pbuffer.Mkey.MKey, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectResponse, com.amadeus.farexpert.fwk.api.pbuffer.Update, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateRequest, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateResponse, com.amadeus.farexpert.product.rulecondservices.proto.RuleTextTemplate, com.google.protobuf.ExtensionRegistry, java.io.BufferedReader, java.io.BufferedWriter, java.io.DataInputStream, java.io.File, java.io.FileInputStream, java.io.FileNotFoundException, java.io.FileOutputStream, java.io.FileWriter, java.io.IOException, java.io.InputStreamReader, java.util.List
- **calls (46):** DisplayResponse, ExtensionRegistry, Integer, Log, MKey, RuleTextTemplate, SelectResponse, String, UpdateResponse, addMkey, baseTemplateName, br, build, clearExtension, currentItem, discontinue, displayRequest, e, evolution, ex, ex1, ex2, existingBT, existingMkey, fakeDisplayResponse, getDeleteFlag, getExtension, getLastModifId, getName, in, out, output, pBufEvol, parseFile, println, selectionBuiler, setDeleteFlag, setExtension, setItemId, setLastModifId, setMkeyStatus, size, toBuilder, updateRequest, updatedMKey, writeTo

## JFXWdb\src_dev\test\FakePBCommunicationImpl.java (java, 11904 bytes)
- **defs:** class IPBCommunicationInterface (L54), field_declaration File (L57), field_declaration File (L60), field_declaration myDebugFlag; (L62), field_declaration myTxnCode; (L64), field_declaration myRegistry; (L66), method setFileName (L68), method @Override (L72)
- **imports (29):** com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.conversation.ConversationException, com.amadeus.farexpert.fwk.api.pbuffer.Data.BLDataWithEvol, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayResponse, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, com.amadeus.farexpert.fwk.api.pbuffer.Mkey.MKey, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectResponse, com.amadeus.farexpert.fwk.api.pbuffer.Update, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateRequest, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateResponse, com.amadeus.farexpert.product.rulecondservices.proto.RuleTextTemplate, com.google.protobuf.ExtensionRegistry, java.io.BufferedReader, java.io.BufferedWriter, java.io.DataInputStream, java.io.File, java.io.FileInputStream, java.io.FileNotFoundException, java.io.FileOutputStream, java.io.FileWriter, java.io.IOException, java.io.InputStreamReader, java.util.List
- **calls (46):** DisplayResponse, ExtensionRegistry, Integer, Log, MKey, RuleTextTemplate, SelectResponse, String, addMkey, baseTemplateName, br, build, clearExtension, currentItem, discontinue, displayRequest, e, evolution, ex, ex1, ex2, existingBT, existingMkey, fakeDisplayResponse, getDeleteFlag, getExtension, getLastModifId, getName, in, newBuilder, out, output, pBufEvol, parseFile, println, selectionBuiler, setDeleteFlag, setExtension, setItemId, setLastModifId, setMkeyStatus, size, toBuilder, updateRequest, updatedMKey, writeTo

## JFXWdb\src_dev\test\TestWdb.java (java, 4255 bytes)
- **defs:** class TestWdb (L17), field_declaration "1A"; (L19), field_declaration "TNCE1A01AD"; (L22), field_declaration "DEVFQT"; (L24), field_declaration "FUNC"; (L26), field_declaration "FT"; (L28), field_declaration "TNCE1A01AD"; (L31), field_declaration "DEVFQT"; (L32)
- **imports (2):** com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (6):** ResponseAutomat, TestAPI, equals, equalsIgnoreCase, setFileName, theTestAPI

## JFXWdc\src\main\java\com\amadeus\farexpert\txn\wdc\WdcTransaction.java (java, 7978 bytes)
- **defs:** class ATCServicesKeys (L48), field_declaration "wdc.welcome.maintransactiontitle"; (L55), field_declaration "com/amadeus/farexpert/help/nego/"; (L57), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L58), field_declaration "com/amadeus/farexpert/product/atcservices/workflow/resources/Workflow.xml"; (L59), field_declaration ourTxnInstance; (L66), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L67), constructor_declaration WdcTransaction (L72)
- **imports (19):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.atcservices.facade.ATCServicesKeys, com.amadeus.farexpert.txn.wdc.facade.WdcFacade, com.amadeus.farexpert.txn.wdc.facade.WdcKeys, com.amadeus.farexpert.txn.wdc.gui.container.WdcCreateFromContainer, com.amadeus.farexpert.txn.wdc.gui.container.WdcPrimaryContainer, com.amadeus.farexpert.txn.wdc.gui.container.WdcSelectionContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (15):** BundleManager, Log, SwingUtilities, UIManager, WdcTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, initNonGraphical, launchNewFlow, ourTxnInstance, setSize, theWorkflow

## JFXWdc\src\test\java\TestWdc.java (java, 3612 bytes)
- **defs:** class TestWdc (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FU"; (L20), field_declaration "QUAL"; (L22)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdc\src_dev\test\TestWdc.java (java, 3574 bytes)
- **defs:** class TestWdc (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FU"; (L20), field_declaration "QUAL"; (L22)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdd\src\main\java\com\amadeus\farexpert\txn\wdd\WddTransaction.java (java, 15469 bytes)
- **defs:** class IWddDataEntityAttributes (L75), field_declaration Fares"; (L82), field_declaration "com/amadeus/farexpert/txn/wdd/resources/"; (L85), field_declaration "com/amadeus/farexpert/help/ddf/farexpertddf_v1.0-generic-en.hs"; (L88), field_declaration "com/amadeus/farexpert/help/ddf/HelpTable.xml"; (L91), field_declaration myOpenFlowButton; (L97), field_declaration myCreateFlowButton; (L100), field_declaration ourTxnInstance; (L107)
- **imports (26):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.facade.IFacade, com.amadeus.farexpert.fwk.api.facade.RequestException, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.fwk.api.workflow.IWorkflowExceptionHandler, com.amadeus.farexpert.fwk.api.workflow.WorkflowException, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.txn.wdd.businessdata.IWddDataEntityAttributes, com.amadeus.farexpert.txn.wdd.facade.IWddKeys, com.amadeus.farexpert.txn.wdd.facade.WddFacade, java.awt.FlowLayout, java.awt.Font, java.awt.Insets, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.util.Date, javax.swing.JButton, javax.swing.JOptionPane, javax.swing.JPanel, javax.swing.UIManager
- **calls (24):** BundleManager, LocaggProduct, Log, UIManager, addActionToButton, addComponentHelp, addFlow, enableOnAvailability, getClass, getDate, getErrorCode, getName, getRefDate, getSize, getStyle, launchNewCreateFlow, launchNewSelectFlow, myCreateFlowButton, myOpenFlowButton, myOptionsPanel, ourTxnInstance, registerTxn, theWorkflow, txn

## JFXWdd\src\test\java\TestWDD.java (java, 3248 bytes)
- **defs:** class TestWDD (L9), field_declaration "FUNC"; (L11), field_declaration "FR"; (L12), field_declaration "TNCE1A01AD"; (L13), field_declaration "DEVFQT"; (L14), field_declaration "QUAL"; (L16), field_declaration "FR"; (L17), field_declaration "TNCE1A01AD"; (L18)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdd\src_dev\test\TestWDD.java (java, 3243 bytes)
- **defs:** class TestWDD (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "DEVFQT"; (L15), field_declaration "QUAL"; (L17), field_declaration "FR"; (L18), field_declaration "TNCE1A01AD"; (L19)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdr\src\main\java\com\amadeus\farexpert\txn\wdr\WdrTransaction.java (java, 9391 bytes)
- **defs:** class IFlowLauncher (L54), field_declaration "wdr"; (L65), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L67), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L68), field_declaration "com/amadeus/farexpert/fwk/laf/images/icons/"; (L70), field_declaration "com/amadeus/farexpert/product/rulecondservices/workflow/resources/"; (L72), field_declaration myTxnInstance; (L80), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L82)
- **imports (23):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.product.rulecondservices.facade.RuleCondServicesKeys, com.amadeus.farexpert.product.ruleservices.facade.RuleKeys, com.amadeus.farexpert.txn.wdr.facade.WdrFacade, com.amadeus.farexpert.txn.wdr.facade.WdrKeys, com.amadeus.farexpert.txn.wdr.gui.container.WdrCreateFromContainer, com.amadeus.farexpert.txn.wdr.gui.container.WdrPrimaryContainer, com.amadeus.farexpert.txn.wdr.gui.container.WdrSelectionContainer, java.awt.EventQueue, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JPanel, javax.swing.UIManager
- **calls (20):** BundleManager, EventQueue, LocaggProduct, Log, UIManager, WdrTransaction, aTxn, addActionListener, addComponentHelp, addFlow, ex, getClass, getIFlowManager, getName, getOptionsPanel, initNonGraphical, launchNewFlow, myTxnInstance, setSize, theWorkflow

## JFXWdr\src\test\java\TestWdr.java (java, 3833 bytes)
- **defs:** class TestWdr (L11), field_declaration "USER"; (L13), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L15), field_declaration "1A0FRNCEDDF"; (L16), field_declaration "FUNC"; (L18), field_declaration "FU"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdr\src_dev\test\TestWdr.java (java, 3833 bytes)
- **defs:** class TestWdr (L11), field_declaration "USER"; (L13), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L15), field_declaration "1A0FRNCEDDF"; (L16), field_declaration "FUNC"; (L18), field_declaration "FU"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWds\src\main\java\com\amadeus\farexpert\txn\wds\WdsTransaction.java (java, 5321 bytes)
- **defs:** class IFlowLauncher (L18), field_declaration "com/amadeus/farexpert/txn/wds/resources/"; (L23), field_declaration myTxnInstance; (L25), constructor_declaration WdsTransaction (L28), method @Override (L33), method @Override (L54), method getTxnInstance (L59), method @Override (L64)
- **imports (14):** com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.dtservices.AbstractDTTransaction, com.amadeus.farexpert.product.dtservices.facade.DTDataKeys, com.amadeus.farexpert.product.dtservices.facade.DTProductKeys, com.amadeus.farexpert.txn.wds.facade.WdsDataKeys, com.amadeus.farexpert.txn.wds.facade.WdsFacade, com.amadeus.farexpert.txn.wds.gui.container.WdsCreateFromContainer, com.amadeus.farexpert.txn.wds.gui.container.WdsPrimaryContainer, com.amadeus.farexpert.txn.wds.gui.container.WdsSelectionContainer
- **calls (15):** BundleManager, Log, WdsTransaction, aTxn, addComponentHelp, addFlow, ex, getClass, getIFlowManager, getName, initNonGraphical, initializeTransaction, launchNewFlow, myTxnInstance, theWorkflow

## JFXWds\src\test\java\TestWds.java (java, 3661 bytes)
- **defs:** class TestWds (L11), field_declaration "USER"; (L13), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L15), field_declaration "1A0FRNCEDDF"; (L16), field_declaration "FUNC"; (L18), field_declaration "FU"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWds\src_dev\test\TestWds.java (java, 3617 bytes)
- **defs:** class TestWds (L11), field_declaration "USER"; (L13), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L15), field_declaration "1A0FRNCEDDF"; (L16), field_declaration "FUNC"; (L18), field_declaration "FU"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdt\src\main\java\com\amadeus\farexpert\txn\wdt\WdtTransaction.java (java, 4807 bytes)
- **defs:** class AbstractDTTransaction (L38), field_declaration "com/amadeus/farexpert/txn/wdt/resources/"; (L43), field_declaration "com/amadeus/farexpert/txn/wdt/workflow/resources/"; (L47), field_declaration myTxnInstance; (L53), field_declaration 0; (L56), constructor_declaration WdtTransaction (L67), method launchNewFlow (L72), method getFictitiousTblNb (L98)
- **imports (14):** com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.dtservices.AbstractDTTransaction, com.amadeus.farexpert.product.dtservices.facade.DTDataKeys, com.amadeus.farexpert.product.dtservices.facade.DTProductKeys, com.amadeus.farexpert.product.dtservices.gui.container.NewIdentifierContainer, com.amadeus.farexpert.product.dtservices.gui.container.SearchContainer, com.amadeus.farexpert.txn.wdt.facade.WdtDataKeys, com.amadeus.farexpert.txn.wdt.facade.WdtFacade, com.amadeus.farexpert.txn.wdt.gui.container.WdtPrimaryContainer, java.util.Date
- **calls (11):** BundleManager, Log, aTxn, addComponentHelp, addFlow, getDate, getRefDate, initNonGraphical, initializeTransaction, myTxnInstance, theWorkflow

## JFXWdt\src\test\java\LaunchWdt.java (java, 4047 bytes)
- **defs:** class LaunchWdt (L11), field_declaration "USER"; (L13), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "FUNC"; (L18), field_declaration "FR"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdt\src_dev\test\LaunchWdt.java (java, 4042 bytes)
- **defs:** class LaunchWdt (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCERWT"; (L17), field_declaration "FUNC"; (L19), field_declaration "FR"; (L20), field_declaration "QUAL"; (L22)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdw\src\main\java\com\amadeus\farexpert\txn\wdw\WdwTransaction.java (java, 6750 bytes)
- **defs:** class AbstractStdTransaction (L49), field_declaration module"; (L55), field_declaration "com/amadeus/farexpert/help/dynamicwaiver/onlinehelp_v1.0-generic-en.hs"; (L58), field_declaration "dynamicwaiver"; (L59), field_declaration "com/amadeus/farexpert/txn/wdw/resources/HelpTable.xml"; (L61), field_declaration "com/amadeus/farexpert/txn/wdw/workflow/resources/Workflow.xml"; (L63), field_declaration 950; (L66), field_declaration 655; (L67)
- **imports (17):** com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.txn.wdw.facade.WdwFacade, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.SwingUtilities, javax.swing.UIManager, static com.amadeus.farexpert.IProductKeys.EXT_ICON, static com.amadeus.farexpert.IProductKeys.EXT_SELECTION, static com.amadeus.farexpert.txn.wdw.facade.WdwKeys.EXT_PRIMARY, static com.amadeus.farexpert.txn.wdw.facade.WdwKeys.TXN_BUNDLE_PATH, static com.amadeus.farexpert.txn.wdw.facade.WdwKeys.TXN_NAME
- **calls (14):** BundleManager, LocaggProduct, Log, SwingUtilities, UIManager, aTxn, addActionListener, addComponentHelp, addFlow, initNonGraphical, launchNewFlow, myTxnInstance, setSize, theWorkflow

## JFXWdw\src\test\java\TestWdw.java (java, 5225 bytes)
- **defs:** class TestWdw (L18), field_declaration "USER"; (L20), field_declaration "PWD"; (L21), field_declaration "1A0FRNCERWT"; (L22), field_declaration "1A0FRNCERWT"; (L23), field_declaration "FUNC"; (L25), field_declaration "FQ"; (L26), field_declaration "QUAL"; (L28)
- **imports (4):** com.amadeus.farexpert.fwk.api.model.OfficeID, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (10):** OfficeID, ResponseAutomat, TestAPI, equals, equalsIgnoreCase, setFileName, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdw\src\test\java\FakePBCommunicationImpl.java (java, 10707 bytes)
- **defs:** class IPBCommunicationInterface (L53), field_declaration File (L56), method setFileName (L58), method @Override (L62), method @Override (L101), method @Override (L145), method parseFile (L217), method @Override (L244)
- **imports (30):** com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.conversation.ConversationException, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayResponse, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, com.amadeus.farexpert.fwk.api.pbuffer.Mkey.MKey, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectResponse, com.amadeus.farexpert.fwk.api.pbuffer.Update, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateRequest, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateResponse, com.amadeus.farexpert.txn.wdw.proto.RCS3EmbeddedMKeyMessage, com.amadeus.farexpert.txn.wdw.proto.RCS3T978DataMessage, com.amadeus.farexpert.txn.wdw.proto.RCS3T986DataMessage, com.amadeus.farexpert.txn.wdw.proto.RCS3T990DataMessage, com.amadeus.farexpert.txn.wdw.proto.RCS3T996DataMessage, com.amadeus.farexpert.txn.wdw.proto.WAIVDataMessage, com.amadeus.farexpert.txn.wdw.proto.WAIVErrorPathMessage, com.amadeus.farexpert.txn.wdw.proto.WAIVMKeyMessage, com.google.protobuf.ExtensionRegistry, java.io.File, java.io.FileInputStream, java.io.FileNotFoundException, java.io.FileOutputStream, java.io.IOException, java.util.List
- **calls (48):** DisplayResponse, ExtensionRegistry, Log, RCS3EmbeddedMKeyMessage, RCS3T978DataMessage, RCS3T986DataMessage, RCS3T990DataMessage, RCS3T996DataMessage, SelectResponse, UpdateResponse, WAIVDataMessage, WAIVErrorPathMessage, WAIVMKeyMessage, build, carrierCode, clearData, displayMKey, displayRequest, e, ex, ex1, ex2, existingMkey, existingMkeyList, fakeDisplayResponse, getClass, getMkeyList, getName, mkeyBuilder, output, ownerID, parseFile, println, responseMKey, selectMKey, selectRequest, selectionBuiler, templateFlag, theResponse, toBuilder, toString, toUpdateMKey, updateRequest, waivExistMKey, waivExistingMKey, waivUpdMKey, waiverCode, writeTo

## JFXWdw\src_dev\test\FakePBCommunicationImpl.java (java, 10776 bytes)
- **defs:** class IPBCommunicationInterface (L55), field_declaration File (L58), method setFileName (L60), method @Override (L64), method @Override (L103), method @Override (L147), method parseFile (L219), method @Override (L246)
- **imports (30):** com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.conversation.ConversationException, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayResponse, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, com.amadeus.farexpert.fwk.api.pbuffer.Mkey.MKey, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectResponse, com.amadeus.farexpert.fwk.api.pbuffer.Update, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateRequest, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateResponse, com.amadeus.farexpert.txn.wdw.proto.RCS3EmbeddedMKeyMessage, com.amadeus.farexpert.txn.wdw.proto.RCS3T978DataMessage, com.amadeus.farexpert.txn.wdw.proto.RCS3T986DataMessage, com.amadeus.farexpert.txn.wdw.proto.RCS3T990DataMessage, com.amadeus.farexpert.txn.wdw.proto.RCS3T996DataMessage, com.amadeus.farexpert.txn.wdw.proto.WAIVDataMessage, com.amadeus.farexpert.txn.wdw.proto.WAIVErrorPathMessage, com.amadeus.farexpert.txn.wdw.proto.WAIVMKeyMessage, com.google.protobuf.ExtensionRegistry, java.io.File, java.io.FileInputStream, java.io.FileNotFoundException, java.io.FileOutputStream, java.io.IOException, java.util.List
- **calls (48):** DisplayResponse, ExtensionRegistry, Log, RCS3EmbeddedMKeyMessage, RCS3T978DataMessage, RCS3T986DataMessage, RCS3T990DataMessage, RCS3T996DataMessage, SelectResponse, WAIVDataMessage, WAIVErrorPathMessage, WAIVMKeyMessage, build, carrierCode, clearData, displayMKey, displayRequest, e, ex, ex1, ex2, existingMkey, existingMkeyList, fakeDisplayResponse, getClass, getMkeyList, getName, mkeyBuilder, newBuilder, output, ownerID, parseFile, println, responseMKey, selectMKey, selectRequest, selectionBuiler, templateFlag, theResponse, toBuilder, toString, toUpdateMKey, updateRequest, waivExistMKey, waivExistingMKey, waivUpdMKey, waiverCode, writeTo

## JFXWdx\src\main\java\com\amadeus\farexpert\txn\wdx\WdxTransaction.java (java, 10478 bytes)
- **defs:** class AbstractStdTransaction (L73), field_declaration "wdx"; (L83), field_declaration "com/amadeus/farexpert/txn/wdx/resources/"; (L86), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L93), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L96), field_declaration "com/amadeus/farexpert/help/nego"; (L99), field_declaration myTxnInstance; (L111), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L114)
- **imports (21):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.ruledefservices.facade.RuleDefKeys, com.amadeus.farexpert.txn.wdx.facade.WdxFacade, com.amadeus.farexpert.txn.wdx.facade.WdxKeys, com.amadeus.farexpert.txn.wdx.gui.container.WdxCreateFromContainer, com.amadeus.farexpert.txn.wdx.gui.container.WdxDisplayContainer, com.amadeus.farexpert.txn.wdx.gui.container.WdxSelectionContainer, com.amadeus.farexpert.txn.wdx.gui.container.WdxUpdateContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JPanel, javax.swing.UIManager
- **calls (14):** BundleManager, Log, UIManager, WdxTransaction, aTxn, addComponentHelp, addFlow, getIFlowManager, getOptionsPanel, launchNewFlow, myStartFlowButton, myTxnInstance, registerTxn, theWorkflow

## JFXWdw\src_dev\test\TestWdw.java (java, 5220 bytes)
- **defs:** class TestWdw (L19), field_declaration "USER"; (L21), field_declaration "PWD"; (L22), field_declaration "1A0FRNCERWT"; (L23), field_declaration "1A0FRNCERWT"; (L24), field_declaration "FUNC"; (L26), field_declaration "FQ"; (L27), field_declaration "QUAL"; (L29)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (10):** OfficeID, ResponseAutomat, TestAPI, equals, equalsIgnoreCase, setFileName, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdx\src\test\java\TestWdx.java (java, 3885 bytes)
- **defs:** class TestWdx (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FU"; (L20), field_declaration "QUAL"; (L22)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdx\src_dev\test\TestWdx.java (java, 3880 bytes)
- **defs:** class TestWdx (L13), field_declaration "USER"; (L15), field_declaration "PWD"; (L16), field_declaration "1A0FRNCERWT"; (L17), field_declaration "1A0FRNCEDDF"; (L18), field_declaration "FUNC"; (L20), field_declaration "FU"; (L21), field_declaration "QUAL"; (L23)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdy\src\test\java\TestWdy.java (java, 3819 bytes)
- **defs:** class TestWdy (L11), field_declaration "USER"; (L13), field_declaration "PWD"; (L14), field_declaration "1A0FRNCERWT"; (L15), field_declaration "1A0FRNCEDDF"; (L16), field_declaration "FUNC"; (L18), field_declaration "FU"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdy\src_dev\test\TestWdy.java (java, 3814 bytes)
- **defs:** class TestWdy (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FU"; (L20), field_declaration "QUAL"; (L22)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWdy\src\main\java\com\amadeus\farexpert\txn\wdy\WdyTransaction.java (java, 10165 bytes)
- **defs:** class AbstractStdTransaction (L40), field_declaration "wdy.welcome.maintransactiontitle"; (L47), field_declaration "wdy"; (L50), field_declaration "com/amadeus/farexpert/txn/wdy/resources/"; (L53), field_declaration "discontinue.gif"; (L57), field_declaration "contentview.gif"; (L60), field_declaration "discontinue_date.gif"; (L63), field_declaration "dummySpacer.gif"; (L66)
- **imports (17):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.routingservices.facade.RoutingKeys, com.amadeus.farexpert.product.routingservices.gui.container.RoutingCreateFromContainer, com.amadeus.farexpert.txn.wdy.facade.WdyFacade, com.amadeus.farexpert.txn.wdy.gui.container.WdyCreateFromContainer, com.amadeus.farexpert.txn.wdy.gui.container.WdySelectionContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.UIManager
- **calls (13):** BundleManager, Log, UIManager, WdyTransaction, aTxn, addComponentHelp, addFlow, getIFlowManager, launchNewFlow, myStartFlowButton, myTxnInstance, registerTxn, theWorkflow

## JFXWec\src\main\java\com\amadeus\farexpert\txn\wec\WecTransaction.java (java, 5051 bytes)
- **defs:** class WecKeys (L40), field_declaration Code"; (L47), field_declaration "com/amadeus/farexpert/txn/wec/workflow/resources/Workflow.xml"; (L50), field_declaration myTxnInstance; (L57), constructor_declaration WecTransaction (L62), method launchNewFlow (L70), method initNonGraphical (L88), method initializeTransaction (L94)
- **imports (14):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.txn.wec.facade.WecFacade, com.amadeus.farexpert.txn.wec.facade.WecKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.JLabel, javax.swing.JPanel, javax.swing.UIManager
- **calls (15):** BundleManager, Log, UIManager, WecTransaction, aTxn, aWelcomePage, addActionListener, addFlow, getComponent, getIFlowManager, initNonGraphical, launchNewFlow, myTxnInstance, setIcon, theWorkflow

## JFXWec\src\test\java\FakePBCommunicationImpl.java (java, 12972 bytes)
- **defs:** class IPBCommunicationInterface (L56), field_declaration File (L59), field_declaration myDebugFlag; (L61), field_declaration myTxnCode; (L63), field_declaration myRegistry; (L65), method setFileName (L67), method @Override (L71), method @Override (L111)
- **imports (32):** com.amadeus.farexpert.fwk.api.conversation.ConversationException, com.amadeus.farexpert.fwk.api.pbuffer.Data.BLDataWithEvol, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayResponse, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, com.amadeus.farexpert.fwk.api.pbuffer.Mkey.MKey, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectResponse, com.amadeus.farexpert.fwk.api.pbuffer.Update, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateRequest, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateResponse, com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.farexpert.gui.table.data.DefaultDataElementList, com.amadeus.farexpert.gui.table.data.IDataElement, com.amadeus.farexpert.gui.table.data.IDataElementList, com.amadeus.farexpert.gui.util.DateUtils, com.amadeus.farexpert.txn.wec.WecTransaction, com.amadeus.farexpert.txn.wec.facade.adapter.DataElement, com.amadeus.farexpert.txn.wec.proto.Equipment, com.google.protobuf.ExtensionRegistry, java.io.File, java.io.FileInputStream, java.io.FileNotFoundException, java.io.FileOutputStream, java.io.IOException, java.text.ParseException, java.util.Date, java.util.List
- **calls (53):** BLDataWithEvol, DateUtils, DisplayResponse, Equipment, ExtensionRegistry, FQDate, MKey, SelectResponse, UpdateRequest, UpdateResponse, WecTransaction, addMkey, build, clearExtension, currentEC, currentRow, dataBuilder, disDate, discontinue, displayRequest, e, effDate, equals, equipmentCode, equipmentList, ex, ex1, ex2, existingEC, existingMkey, fakeDisplayResponse, getDate, getDeleteFlag, getExtension, getLastModifId, getRefDate, getRefDateProvider, myData, output, parseFile, println, selectionBuiler, setDeleteFlag, setDiscontinueDate, setEffectiveDate, setExtension, setLastModifId, setMkeyStatus, size, toBuilder, today, updateRequest, writeTo

## JFXWec\src\test\java\TestWec.java (java, 4451 bytes)
- **defs:** class TestWec (L18), field_declaration "1A"; (L20), field_declaration "TNCE1A01AD"; (L23), field_declaration "DEVFQT"; (L25), field_declaration "FUNC"; (L27), field_declaration "FT"; (L29), field_declaration "TNCE1A01AD"; (L32), field_declaration "DEVFQT"; (L33)
- **imports (5):** com.amadeus.farexpert.fwk.ApplicationImpl, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, test.StandAlonePBCommunicationInterfaceImpl, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ApplicationImpl, ResponseAutomat, TestAPI, equals, equalsIgnoreCase, setFileName, theTestAPI

## JFXWec\src_dev\test\FakePBCommunicationImpl.java (java, 13003 bytes)
- **defs:** class IPBCommunicationInterface (L58), field_declaration File (L61), field_declaration myDebugFlag; (L63), field_declaration myTxnCode; (L65), field_declaration myRegistry; (L67), method setFileName (L69), method @Override (L73), method @Override (L113)
- **imports (32):** com.amadeus.farexpert.fwk.api.conversation.ConversationException, com.amadeus.farexpert.fwk.api.pbuffer.Data.BLDataWithEvol, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayRequest, com.amadeus.farexpert.fwk.api.pbuffer.Display.DisplayResponse, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, com.amadeus.farexpert.fwk.api.pbuffer.Mkey.MKey, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectHistoryResponse, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectRequest, com.amadeus.farexpert.fwk.api.pbuffer.Select.SelectResponse, com.amadeus.farexpert.fwk.api.pbuffer.Update, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateRequest, com.amadeus.farexpert.fwk.api.pbuffer.Update.UpdateResponse, com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.farexpert.gui.table.data.DefaultDataElementList, com.amadeus.farexpert.gui.table.data.IDataElement, com.amadeus.farexpert.gui.table.data.IDataElementList, com.amadeus.farexpert.gui.util.DateUtils, com.amadeus.farexpert.txn.wec.WecTransaction, com.amadeus.farexpert.txn.wec.facade.adapter.DataElement, com.amadeus.farexpert.txn.wec.proto.Equipment, com.google.protobuf.ExtensionRegistry, java.io.File, java.io.FileInputStream, java.io.FileNotFoundException, java.io.FileOutputStream, java.io.IOException, java.text.ParseException, java.util.Date, java.util.List
- **calls (52):** BLDataWithEvol, DateUtils, DisplayResponse, Equipment, ExtensionRegistry, FQDate, MKey, SelectResponse, WecTransaction, addMkey, build, clearExtension, currentEC, currentRow, dataBuilder, disDate, discontinue, displayRequest, e, effDate, equals, equipmentCode, equipmentList, ex, ex1, ex2, existingEC, existingMkey, fakeDisplayResponse, getDate, getDeleteFlag, getExtension, getLastModifId, getRefDate, getRefDateProvider, myData, newBuilder, output, parseFile, println, selectionBuiler, setDeleteFlag, setDiscontinueDate, setEffectiveDate, setExtension, setLastModifId, setMkeyStatus, size, toBuilder, today, updateRequest, writeTo

## JFXWec\src_dev\test\TestWec.java (java, 4394 bytes)
- **defs:** class TestWec (L18), field_declaration "1A"; (L20), field_declaration "TNCE1A01AD"; (L23), field_declaration "DEVFQT"; (L25), field_declaration "FUNC"; (L27), field_declaration "FT"; (L29), field_declaration "TNCE1A01AD"; (L32), field_declaration "DEVFQT"; (L33)
- **imports (3):** com.amadeus.farexpert.fwk.ApplicationImpl, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ApplicationImpl, ResponseAutomat, TestAPI, equals, equalsIgnoreCase, setFileName, theTestAPI

## JFXWfj\src\test\java\TestWfj.java (java, 4467 bytes)
- **defs:** class TestWfj (L14), field_declaration "FUNC"; (L16), field_declaration "FR"; (L17), field_declaration "TNCE1A01AD"; (L18), field_declaration "1A"; (L19), field_declaration "DEVFQT"; (L20), field_declaration "QUAL"; (L22), field_declaration "FR"; (L23)
- **imports (5):** com.amadeus.farexpert.fwk.api.model.OfficeID, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, test.TestAPI, validation.testtool.PBResponseAutomat.PBResponseAutomat, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (10):** OfficeID, ResponseAutomat, TestAPI, equals, loadConfiguration, setTestFilePath, theDatabase, theLogin, thePwd, theTestAPI

## JFXWfj\src_dev\test\TestWfj.java (java, 4462 bytes)
- **defs:** class TestWfj (L15), field_declaration "FUNC"; (L17), field_declaration "FR"; (L18), field_declaration "TNCE1A01AD"; (L19), field_declaration "1A"; (L20), field_declaration "DEVFQT"; (L21), field_declaration "QUAL"; (L23), field_declaration "FR"; (L24)
- **imports (4):** com.amadeus.farexpert.fwk.api.model.OfficeID, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, validation.testtool.PBResponseAutomat.PBResponseAutomat, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (10):** OfficeID, ResponseAutomat, TestAPI, equals, loadConfiguration, setTestFilePath, theDatabase, theLogin, thePwd, theTestAPI

## JFXWfj\src\main\java\com\amadeus\farexpert\txn\wfj\WfjTransaction.java (java, 8822 bytes)
- **defs:** class AbstractFareTransaction (L46), field_declaration module"; (L53), field_declaration "wfj"; (L56), field_declaration "com/amadeus/farexpert/txn/wfj/resources/"; (L59), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L63), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L66), field_declaration "com/amadeus/farexpert/txn/wfj/workflow/resources/wfj.xml"; (L69), field_declaration myTxnInstance; (L81)
- **imports (14):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.farejava.txn.AbstractFareTransaction, com.amadeus.farexpert.txn.wfj.facade.WfjFacade, com.amadeus.farexpert.txn.wfj.facade.WfjKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.JPanel, javax.swing.UIManager
- **calls (14):** BundleManager, Log, UIManager, WfjTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, getOptionsPanel, launchNewFlow, myTxnInstance, registerTxn, theWorkflow

## JFXWfk\src\main\java\com\amadeus\farexpert\txn\wfk\WfkTransaction.java (java, 8815 bytes)
- **defs:** class AbstractFareTransaction (L49), field_declaration Module"; (L56), field_declaration "wfk"; (L59), field_declaration "com/amadeus/farexpert/txn/wfk/resources/"; (L62), field_declaration "com/amadeus/farexpert/txn/wfk/workflow/resources/wfk.xml"; (L66), field_declaration myTxnInstance; (L78), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L80), constructor_declaration WfkTransaction (L90)
- **imports (15):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.farejava.txn.AbstractFareTransaction, com.amadeus.farexpert.txn.wfk.facade.WfkFacade, com.amadeus.farexpert.txn.wfk.facade.WfkKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.JPanel, javax.swing.UIManager
- **calls (14):** BundleManager, Log, UIManager, WfkTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, getOptionsPanel, launchNewFlow, myTxnInstance, registerTxn, theWorkflow

## JFXWfk\src\test\java\TestWfk.java (java, 2741 bytes)
- **defs:** class TestWfk (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWfm\src\main\java\com\amadeus\farexpert\txn\wfm\WfmTransaction.java (java, 8806 bytes)
- **defs:** class AbstractFareTransaction (L49), field_declaration Module"; (L56), field_declaration "wfm"; (L59), field_declaration "com/amadeus/farexpert/txn/wfm/resources/"; (L62), field_declaration "com/amadeus/farexpert/txn/wfm/workflow/resources/wfm.xml"; (L66), field_declaration myTxnInstance; (L78), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L80), constructor_declaration WfmTransaction (L90)
- **imports (15):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.fare.txn.AbstractFareTransaction, com.amadeus.farexpert.txn.wfm.facade.WfmFacade, com.amadeus.farexpert.txn.wfm.facade.WfmKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.JPanel, javax.swing.UIManager
- **calls (14):** BundleManager, Log, UIManager, WfmTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, getOptionsPanel, launchNewFlow, myTxnInstance, registerTxn, theWorkflow

## JFXWfk\src_dev\test\TestWfk.java (java, 2736 bytes)
- **defs:** class TestWfk (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWfm\src\test\java\TestWfm.java (java, 2741 bytes)
- **defs:** class TestWfm (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWfm\src_dev\test\TestWfm.java (java, 2736 bytes)
- **defs:** class TestWfm (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWfn\src\main\java\com\amadeus\farexpert\txn\wfn\WfnTransaction.java (java, 8813 bytes)
- **defs:** class AbstractFareTransaction (L46), field_declaration module"; (L53), field_declaration "wfn"; (L56), field_declaration "com/amadeus/farexpert/txn/wfn/resources/"; (L59), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L63), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L66), field_declaration "com/amadeus/farexpert/txn/wfn/workflow/resources/wfn.xml"; (L69), field_declaration myTxnInstance; (L81)
- **imports (14):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.fare.txn.AbstractFareTransaction, com.amadeus.farexpert.txn.wfn.facade.WfnFacade, com.amadeus.farexpert.txn.wfn.facade.WfnKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.JPanel, javax.swing.UIManager
- **calls (14):** BundleManager, Log, UIManager, WfnTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, getOptionsPanel, launchNewFlow, myTxnInstance, registerTxn, theWorkflow

## JFXWfn\src_dev\test\TestWfn.java (java, 2736 bytes)
- **defs:** class TestWfn (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWfn\src\test\java\TestWfn.java (java, 2741 bytes)
- **defs:** class TestWfn (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWfp\src\test\java\TestWfp.java (java, 3276 bytes)
- **defs:** class TestWfp (L9), field_declaration "FUNC"; (L11), field_declaration "FR"; (L12), field_declaration "TNCE1A01AD"; (L13), field_declaration "DEVFQT"; (L14), field_declaration "QUAL"; (L16), field_declaration "FR"; (L17), field_declaration "TNCE1A01AD"; (L18)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWfp\src\main\java\com\amadeus\farexpert\txn\wfp\WfpTransaction.java (java, 9452 bytes)
- **defs:** class AbstractStdTransaction (L55), field_declaration Module"; (L62), field_declaration "com/amadeus/farexpert/txn/wfp/resources/"; (L65), field_declaration myTxnInstance; (L78), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L80), constructor_declaration WfpTransaction (L90), method initNonGraphical (L106), method launchNewFlow (L123)
- **imports (19):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.IValKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.fareservices.facade.FareKeys, com.amadeus.farexpert.txn.wfp.facade.WfpFacade, com.amadeus.farexpert.txn.wfp.facade.WfpKeys, com.amadeus.farexpert.txn.wfp.gui.container.WfpDisplayContainer, com.amadeus.farexpert.txn.wfp.gui.container.WfpSelectionContainer, com.amadeus.farexpert.txn.wfp.gui.container.WfpUpdateContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.UIManager
- **calls (13):** BundleManager, Log, UIManager, WfpTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, initNonGraphical, launchNewFlow, myTxnInstance, theWorkflow

## JFXWfp\src_dev\test\TestWfp.java (java, 3271 bytes)
- **defs:** class TestWfp (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "DEVFQT"; (L15), field_declaration "QUAL"; (L17), field_declaration "FR"; (L18), field_declaration "TNCE1A01AD"; (L19)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWfu\src\main\java\com\amadeus\farexpert\txn\wfu\WfuTransaction.java (java, 5302 bytes)
- **defs:** class WfuKeys (L45), field_declaration "com/amadeus/farexpert/txn/wfu/resources/"; (L51), field_declaration myTxnInstance; (L53), field_declaration BUNDLE_PATH; (L55), field_declaration "com/amadeus/farexpert/txn/wfu/workflow/resources/"; (L57), field_declaration "ManageSellingUpdaters.xml"; (L59), constructor_declaration WfuTransaction (L61), method getName (L73)
- **imports (11):** com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.markupservices.AbstractMarkupTransaction, com.amadeus.farexpert.txn.wfu.facade.WfuFacade, com.amadeus.farexpert.txn.wfu.facade.WfuKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.UIManager
- **calls (14):** BundleManager, Log, UIManager, WfuTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, initNonGraphical, initializeTransaction, launchNewFlow, myTxnInstance, theWorkflow

## JFXWfu\src\test\java\TestWfu.java (java, 3524 bytes)
- **defs:** class TestWfu (L11), field_declaration "1A0FRNCERWT"; (L13), field_declaration "1A0FRNCEDDF"; (L14), field_declaration "USER"; (L15), field_declaration "PWD"; (L16), field_declaration "FUNC"; (L18), field_declaration "FQ"; (L19), field_declaration "QUAL"; (L21)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (9):** OfficeID, ResponseAutomat, TestAPI, equals, equalsIgnoreCase, theDatabase, theLogin, thePwd, theTestAPI

## JFXWfu\src_dev\test\TestWfu.java (java, 3519 bytes)
- **defs:** class TestWfu (L12), field_declaration "1A0FRNCERWT"; (L14), field_declaration "1A0FRNCEDDF"; (L15), field_declaration "USER"; (L16), field_declaration "PWD"; (L17), field_declaration "FUNC"; (L19), field_declaration "FQ"; (L20), field_declaration "QUAL"; (L22)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (9):** OfficeID, ResponseAutomat, TestAPI, equals, equalsIgnoreCase, theDatabase, theLogin, thePwd, theTestAPI

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataCat35Test.java (java, 35911 bytes)
- **defs:** class FarexpertTestCase (L15), field_declaration myBusinessDataCat35; (L17), field_declaration myCat35; (L19), field_declaration myUtilitary; (L21), field_declaration theReqT980; (L23), field_declaration theDataTypes; (L25), field_declaration theT996List; (L27), field_declaration theTkt2; (L29)
- **imports (9):** com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.testtools.FarexpertTestCase, com.sun.msv.datatype.xsd.regex.ParseException, java.util.ArrayList, test.DummyDEResponse, test.TestAPI
- **calls (72):** DummyDEResponse, FQDate, Integer, TestAPI, assertEquals, assertTrue, doTest, e, ex, get, getBaggageNumber, getBaggageUnit, getComNetGrossIndic1, getComNetGrossIndic2, getCommissionAmount1, getCommissionAmount1Dec, getCommissionAmount2, getCommissionAmount2Dec, getCommissionCurrency1, getCommissionCurrency2, getCommissionPercentage1, getCommissionPercentage2, getDataType, getErrorType, getNumberOfTicketing, getPassengerType, getReportingMethodType, getReservationDiscontinueDate, getReservationEffectiveDate, getTable979Tag, getTable994Tag, getTable996Tag, getTicketingCxr, getTicketingCxrApplication, getTicketingCxrInd, getTicketingDiscontinueDate, getTicketingEffectiveDate, getTravelDiscontinueDate, getTravelEffectiveDate, getUnavailableTag, getUpgradeInCabinService, initApplication, intValue, myBusinessDataCat35, myCat35, myDataEntity, myUtilitary, setUp, size, testNominalCase1, testNominalCase2, testNominalCase3, testNominalCase4, testNominalCase5, testNominalCase6, testNominalCase7, theBusCat35, theBusCat35T996, theBusCat35TktSeg, theBusinessDataCat35, theCat, theDataTypes, theT994, theT996, theT996List, theTable980Key, theTkt, theTktSegList, validateCat35, validateT996, validateTable994, validateTicketingSegment

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataCarriersTest.java (java, 7946 bytes)
- **defs:** class FarexpertTestCase (L18), field_declaration myBusinessDataCarriers; (L20), method setUp (L26), constructor_declaration BusinessDataCarriersTest (L34), method testBusinessDataCarriers (L41), method checkPrerequisite (L45), method testImpl (L48), method checkSuccess (L64)
- **imports (12):** com.amadeus.farexpert.fwk.api.Application, com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.txn.wfu.businessdata.exceptions.WfuResponseException, com.amadeus.farexpert.txn.wfu.gui.component.existing.EmptyExistingException, com.amadeus.testtools.FarexpertTestCase, java.util.ArrayList, java.util.List, test.DummyDEResponse, test.TestAPI
- **calls (25):** DummyDEResponse, TestAPI, assertEquals, assertNotNull, doTest, e, ex, fail, getElementCount, getErrorMessage, getErrorType, initApplication, myBusinessDataCarriers, println, setUp, testNominalCase1, testNominalCase2, testNominalCase3, testNominalCase4, testNominalCase5, testNominalCase6, testNominalCase7, testNominalCase8, theArrayList, theCxrList

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataGeoTest.java (java, 14197 bytes)
- **defs:** class FarexpertTestCase (L15), field_declaration myBusinessDataGeo; (L16), field_declaration myUtilitary; (L17), field_declaration null; (L18), field_declaration null; (L19), field_declaration theReqT980; (L21), field_declaration theDataTypes; (L23), method setUp (L25)
- **imports (9):** com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.testtools.FarexpertTestCase, java.text.ParseException, java.util.ArrayList, test.DummyDEResponse, test.TestAPI
- **calls (29):** DummyDEResponse, FQDate, Integer, TestAPI, assertEquals, assertTrue, doTest, ex, get, getDataType, getErrorType, initApplication, intValue, length, myBusinessDataGeo, myUtilitary, setUp, size, substring, testNominalCase1, testNominalCase2, testNominalCase3, testNominalCase4, theBusinessGeo, theDataTypes, theGeoSequenceList, theTable980Key, theTestGeo, validateGeoSeqEquality

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataRec2SequenceListTest.java (java, 14748 bytes)
- **defs:** class FarexpertTestCase (L14), field_declaration myBusinessDataRec2SequenceList; (L16), field_declaration myUtilitary; (L17), constructor_declaration BusinessDataRec2SequenceListTest (L19), method setUp (L24), constructor_declaration BusinessDataRec2SequenceListTest (L38), method testBusinessDataRec2SequenceList (L45), method checkPrerequisite (L49)
- **imports (8):** com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.testtools.FarexpertTestCase, java.util.ArrayList, test.DummyDEResponse, test.TestAPI
- **calls (39):** DummyDEResponse, FQDate, Integer, TestAPI, assertEquals, assertNotNull, buildRecord2SequencesAndSegmentsForTest, doTest, e1, ex, get, getErrorType, initApplication, intValue, length, myBusinessDataRec2SequenceList, setUp, size, substring, testNominalCase1, testNominalCase2, testNominalCase3, theBusinessRec2, theBusinessRec2StringSeg, theDataTypes, theList1, theList2, theRec2List, theRec2Seg1, theRec2Seg2, theRec2Seg3, theRec2Seg4, theRec2Seq1, theRec2Seq2, theRec2SequenceListList, theTestRec2, theTestRec2StringSeg, validateRec2StringSeg, validateRecord2Equality

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataImpactedRec2Test.java (java, 18396 bytes)
- **defs:** class FarexpertTestCase (L14), field_declaration myBusinessDataImpactRec2; (L16), field_declaration myUtilitary; (L17), field_declaration null; (L19), field_declaration null; (L21), field_declaration theReqT980; (L23), field_declaration theDataTypes; (L25), method setUp (L27)
- **imports (8):** com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.testtools.FarexpertTestCase, java.text.ParseException, java.util.ArrayList, test.DummyDEResponse, test.TestAPI
- **calls (29):** DummyDEResponse, Integer, TestAPI, assertEquals, assertTrue, doTest, ex, get, getDataType, getErrorType, initApplication, intValue, length, myBusinessDataImpactRec2, myUtilitary, parseFQDate_DE, setUp, size, substring, testNominalCase1, testNominalCase2, testNominalCase3, testNominalCase4, theBusinessImpactRec2, theDataTypes, theImpactRec2SequenceList, theTable980Key, theTestImpactRec2, validateImpactRec2SeqEquality

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataRulesTest.java (java, 12547 bytes)
- **defs:** class FarexpertTestCase (L14), field_declaration myBusinessDataRules; (L16), constructor_declaration BusinessDataRulesTest (L18), method setUp (L23), constructor_declaration BusinessDataRulesTest (L35), method testBusinessDataRules (L42), method checkPrerequisite (L46), method testImpl (L51)
- **imports (8):** com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.testtools.FarexpertTestCase, java.util.ArrayList, java.util.List, test.DummyDEResponse, test.TestAPI
- **calls (25):** DummyDEResponse, Integer, TestAPI, assertEquals, assertNotNull, doTest, e, ex, fail, getElementCount, getErrorType, initApplication, intValue, length, myBusinessDataRules, setUp, substring, testDegradedCase2, testNominalCase1, testNominalCase2, testNominalCase3, theArrayList, theDataEntity, theDataTypes, theRulesList

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataTable979Test.java (java, 18733 bytes)
- **defs:** class FarexpertTestCase (L14), field_declaration myBusinessDataTable979; (L16), field_declaration myUtilitary; (L17), field_declaration null; (L18), field_declaration null; (L19), field_declaration theReqT980; (L21), field_declaration theReturnedT980; (L23), field_declaration theDataTypes; (L25)
- **imports (8):** com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.testtools.FarexpertTestCase, java.text.ParseException, java.util.ArrayList, test.DummyDEResponse, test.TestAPI
- **calls (29):** DummyDEResponse, Integer, TestAPI, assertEquals, assertTrue, doTest, ex, get, getDataType, getErrorType, initApplication, intValue, length, myBusinessDataTable979, myUtilitary, parseFQDate_DE, setUp, size, substring, testNominalCase1, testNominalCase2, testNominalCase3, testNominalCase4, theBusinessT979, theDataTypes, theTable979SequenceList, theTable980Key, theTestT979, validateTable979SeqEquality

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataTable980ListTest.java (java, 18046 bytes)
- **defs:** class FarexpertTestCase (L16), field_declaration myBusinessDataTable980List; (L18), field_declaration myUtilitary; (L22), constructor_declaration BusinessDataTable980ListTest (L24), method setUp (L29), constructor_declaration BusinessDataTable980ListTest (L43), method testBusinessDataTable980List (L50), method checkPrerequisite (L54)
- **imports (10):** com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.testtools.FarexpertTestCase, java.text.ParseException, java.util.ArrayList, test.DummyDEResponse, test.TestAPI
- **calls (36):** DummyDEResponse, FQDate, Integer, Log, TestAPI, assertEquals, assertNotNull, assertTrue, doTest, ex, get, getErrorType, getNumberOfSegment, initApplication, intValue, myBusinessDataTable980List, myDataEntity, myUtilitary, println, setUp, size, testNominalCase1, testNominalCase2, testNominalCase3, theBusinessT980, theBusinessT980CorpoSeg, theDataEntity, theDataTypes, theRec2Sequence, theRec2StringSeg, theTable980ListList, theTestT980, theTestT980CorpoSeg, validateCorporateSeg, validateRecord2StringSegment, validateTable980Equality

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataTable980DisplayTest.java (java, 23572 bytes)
- **defs:** class FarexpertTestCase (L15), field_declaration myBusinessDataTable980Display; (L17), field_declaration myUtilitary; (L18), field_declaration null; (L19), field_declaration null; (L20), field_declaration theReqT980; (L22), field_declaration theReturnedT980; (L24), field_declaration theDataTypes; (L26)
- **imports (9):** com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.testtools.FarexpertTestCase, java.text.ParseException, java.util.ArrayList, test.DummyDEResponse, test.TestAPI
- **calls (33):** DummyDEResponse, FQDate, Integer, TestAPI, assertEquals, assertTrue, doTest, ex, get, getDataType, getErrorType, initApplication, intValue, length, myBusinessDataTable980Display, myUtilitary, setUp, size, substring, testNominalCase1, testNominalCase2, testNominalCase3, testNominalCase4, testNominalCase5, theBusinessT980, theDataTypes, theT980Seq1, theT980Seq2, theTable980Key, theTable980SequenceList, theTestT980, validateTable980Equality, validateTable980SeqEquality

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataTable980StateUpdateTest.java (java, 8887 bytes)
- **defs:** class FarexpertTestCase (L14), field_declaration myBusinessDataTable980StateUpdate; (L16), field_declaration myUtilitary; (L17), field_declaration null; (L18), field_declaration null; (L19), field_declaration theFirstT980; (L20), field_declaration theSecondT980; (L21), field_declaration theDataTypes; (L22)
- **imports (8):** com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.testtools.FarexpertTestCase, java.text.ParseException, test.DummyDEResponse, test.TestAPI
- **calls (24):** DummyDEResponse, FQDate, Integer, TestAPI, add, assertEquals, assertTrue, doTest, ex, get, getDataType, getErrorType, initApplication, intValue, length, myBusinessDataTable980StateUpdate, myUtilitary, setUp, size, substring, testNominalCase1, testNominalCase2, theDataTypes, theTable980Key

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataTable980UpdateTest.java (java, 17259 bytes)
- **defs:** class FarexpertTestCase (L16), constructor_declaration BusinessDataTable980UpdateTest (L18), field_declaration myBusinessDataTable980Update; (L23), field_declaration myUtilitary; (L25), field_declaration null; (L27), field_declaration null; (L29), field_declaration theFirstT980; (L31), field_declaration theDataTypes; (L33)
- **imports (9):** com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.testtools.FarexpertTestCase, java.text.ParseException, java.util.ArrayList, test.DummyDEResponse, test.TestAPI
- **calls (35):** DummyDEResponse, FQDate, Integer, TestAPI, assertEquals, assertTrue, doTest, ex, get, getCat35Id, getCatId, getDataType, getErrorType, getNumberOfCorporate, getRecord3OwnerId, getRelationIndicator, getTable979Id, getTable983Id, getTable983RedistributableFlag, getTable983SellFlag, getTable983TicketingFlag, getTable983UpdatableFlag, getTblId, initApplication, intValue, myBusinessDataTable980Update, myUtilitary, setUp, size, substring, testNominalCase1, theDataTypes, theRec2StringSegmentsList, theTable980Key, theTable980SequencesList

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\PadderTest.java (java, 1784 bytes)
- **defs:** class FarexpertTestCase (L9), field_declaration myPadder; (L11), method setUp (L13), constructor_declaration PadderTest (L17), method testPadder (L24), constructor_declaration PadderTest (L28), method checkPrerequisite (L33), method testImpl (L38)
- **imports (4):** com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.farexpert.txn.wfu.businessdata.util.Padder, com.amadeus.testtools.FarexpertTestCase, java.text.ParseException
- **calls (7):** FQDate, String, assertEquals, doTest, myPadder, setUp, testNominalCase1

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\BusinessDataTariffsTest.java (java, 6906 bytes)
- **defs:** class FarexpertTestCase (L14), field_declaration myBusinessDataTariffs; (L16), constructor_declaration BusinessDataTariffsTest (L18), method setUp (L23), constructor_declaration BusinessDataTariffsTest (L33), method testBusinessDataTariffs (L40), method checkPrerequisite (L46), method testImpl (L51)
- **imports (8):** com.amadeus.farexpert.fwk.api.dataentity.DataEntityErrorException, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, com.amadeus.farexpert.fwk.api.dataentity.IErrorTypeAndCode, com.amadeus.testtools.FarexpertTestCase, java.util.ArrayList, java.util.List, test.DummyDEResponse, test.TestAPI
- **calls (22):** DummyDEResponse, Integer, TestAPI, assertEquals, doTest, e, ex, fail, getElementCount, getErrorCode, getErrorType, initApplication, intValue, length, myBusinessDataTariffs, setUp, testDegradedCase2, testNominalCase1, testNominalCase2, testNominalCase3, theArrayList, theTariffsList

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\businessdata\Utils.java (java, 18764 bytes)
- **defs:** class Utils (L11), constructor_declaration Utils (L13), method createRecord2Sequence (L17), method createTable980Key (L79), method createCorporate (L117), method createT980Sequence (L136), method createT979Sequence (L193), method createGeoSequence (L240)
- **imports (5):** com.amadeus.farexpert.gui.business.date.FQDate, com.amadeus.testtools.FarexpertTestCase, java.text.ParseException, java.util.ArrayList, java.util.Date
- **calls (21):** FQDate, convertStringIntoBoolean, createCorporate, e1, theCat, theCorpo, theCorporateseg, theGeoSeq, theImpactRec2Seq, theList1, theRec2Seg1, theRec2Seg2, theRec2Seq1, theRec2StringSeg, theString, theT979Seq, theT980Key, theT980Seq, theT994, theT996, theTk

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\gui\Test_WfuGui.java (java, 1015 bytes)
- **defs:** class Test_WfuGui (L13), method suite (L15)
- **imports (7):** com.amadeus.farexpert.txn.wfu.gui.component.chooser.SeasonalCodeChooserTest, com.amadeus.farexpert.txn.wfu.gui.component.chooser.SeasonalCodeExpertChooserTest, com.amadeus.farexpert.txn.wfu.gui.component.doc.SeasonalCodeDocumentTest, com.amadeus.farexpert.txn.wfu.gui.container.TypeSelectionContainerTest, com.amadeus.farexpert.txn.wfu.gui.container.tabs.ImpactRec2TabTest, junit.framework.Test, junit.framework.TestSuite
- **calls (1):** suite

## JFXWfu\src_junit\com\amadeus\testtools\AllTests.java (java, 3252 bytes)
- **defs:** class AllTests (L46), field_declaration suite"; (L49), method suite (L56), method prepareTest (L64)
- **imports (15):** com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataCarriersTest, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataCat35Test, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataGeoTest, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataImpactedRec2Test, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataRec2SequenceListTest, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataRulesTest, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataTable979Test, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataTable980DisplayTest, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataTable980ListTest, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataTable980StateUpdateTest, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataTable980UpdateTest, com.amadeus.farexpert.txn.wfu.businessdata.BusinessDataTariffsTest, com.amadeus.farexpert.txn.wfu.businessdata.PadderTest, junit.framework.Test, junit.framework.TestSuite
- **calls (2):** lSuite, prepareTest

## JFXWfu\src_junit\com\amadeus\farexpert\txn\wfu\gui\container\TypeSelectionContainerTest.java (java, 2380 bytes)
- **defs:** class TestCase (L44), field_declaration myContainer; (L46), field_declaration myFlow; (L47), method setUp (L52), method testImpl1 (L83)
- **imports (9):** com.amadeus.farexpert.fwk.api.facade.IFacade, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.txn.wfu.WfuTransaction, com.amadeus.farexpert.txn.wfu.facade.WfuFacade, com.amadeus.farexpert.txn.wfu.facade.WfuKeys, com.amadeus.testtools.DummyIWorkflow, com.amadeus.testtools.DummyTxnInstance, junit.framework.TestCase, test.TestAPI
- **calls (3):** TestAPI, WfuTransaction, initApplication

## JFXWfu\src_junit\com\amadeus\testtools\CurrentTest.java (java, 1320 bytes)
- **defs:** class CurrentTest (L35), field_declaration suite"; (L38), method suite (L45), method prepareTest (L54)
- **imports (2):** junit.framework.Test, junit.framework.TestSuite
- **calls (1):** prepareTest

## JFXWfu\src_junit\com\amadeus\testtools\DummyIWorkflow.java (java, 3914 bytes)
- **defs:** class IWorkflow (L16), method start (L18), method sendEvent (L23), method sendUndo (L28), method sendEventToSubFlows (L33), method enqueueEvent (L38), method enqueueUndo (L43), method ignoreEvent (L48)
- **imports (10):** com.amadeus.farexpert.fwk.api.facade.IFacade, com.amadeus.farexpert.fwk.api.facade.RequestCancelledException, com.amadeus.farexpert.fwk.api.workflow.AbortTransitionException, com.amadeus.farexpert.fwk.api.workflow.FinalStateReachException, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.fwk.api.workflow.SubflowsMultiException, com.amadeus.farexpert.fwk.api.workflow.WorkflowException, com.amadeus.farexpert.fwk.gui.container.FQContainer, java.io.Serializable, javax.swing.Icon
- **calls (0):** _none_

## JFXWfu\src_junit\com\amadeus\testtools\FarexpertTestCase.java (java, 3453 bytes)
- **defs:** class junit.framework.TestCase (L35), field_declaration mOut; (L40), constructor_declaration FarexpertTestCase (L48), method setUp (L56), method tearDown (L63), method checkPrerequisite (L72), method testImpl (L80), method checkSuccess (L87)
- **imports (0):** _none_
- **calls (8):** Thread, checkPrerequisite, checkSuccess, doTestExtent, getName, lE, mOut, testImpl

## JFXWfu\src_junit\com\amadeus\testtools\DummyTxnInstance.java (java, 4280 bytes)
- **defs:** class ITxnInstance (L30), method getIHelpManager (L33), method launchHelp (L38), method registerHelp (L43), method registerHelp (L48), method getTxnClassLoader (L53), method loadIcon (L57), method loadEncodedDataFromFile (L62)
- **imports (23):** com.amadeus.farexpert.fwk.api.IDebugInfo, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.conversation.IConversationManager, com.amadeus.farexpert.fwk.api.facade.IFacade, com.amadeus.farexpert.fwk.api.window.IWindowContent, com.amadeus.farexpert.fwk.api.workflow.IFlowManager, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.fwk.api.workflow.IWorkflowExceptionHandler, com.amadeus.farexpert.fwk.api.workflow.limiter.IAvailabilityCountListener, com.amadeus.farexpert.fwk.api.workflow.limiter.IAvailabilityListener, com.amadeus.farexpert.fwk.api.workflow.limiter.IInstanceLimiter, com.amadeus.farexpert.gui.component.IKeyComponent, com.amadeus.farexpert.gui.role.IEncodingSource, com.amadeus.farexpert.gui.role.IHelpManager, com.amadeus.farexpert.gui.role.IRefDateProvider, com.amadeus.farexpert.gui.util.SemiModalDialog, java.awt.Component, java.awt.Container, java.io.IOException, java.io.ObjectInput, java.io.ObjectOutput, javax.swing.JFrame, org.w3c.dom.Document
- **calls (1):** getClassLoader

## JFXWfu\src_junit\com\amadeus\testtools\SampleTest.java (java, 1648 bytes)
- **defs:** class FarexpertTestCase (L29), constructor_declaration SampleTest (L34), method testSample (L41), method checkPrerequisite (L49), method testImpl (L55), method checkSuccess (L63), method testNominalCase1 (L72), method testDegradedCase1 (L82)
- **imports (0):** _none_
- **calls (4):** assertEquals, doTest, testDegradedCase1, testNominalCase1

## JFXWfu\src_junit\com\amadeus\testtools\TestOutput.java (java, 1792 bytes)
- **defs:** class TestOutput (L29), constructor_declaration TestOutput (L34), method display (L44), method error (L56)
- **imports (0):** _none_
- **calls (1):** println

## JFXWfu\src_junit\junitx\util\PrivilegedAccessor.java (java, 1470 bytes)
- **defs:** class PrivilegedAccessor (L9), method invoke (L11), method get (L28)
- **imports (3):** java.lang.reflect.Field, java.lang.reflect.InvocationTargetException, java.lang.reflect.Method
- **calls (6):** e, field, getDeclaredMethod, method, target, theClass

## JFXWfu\src_junit\junitx\util\PrivilegedAccessorError.java (java, 168 bytes)
- **defs:** class RuntimeException (L3), constructor_declaration PrivilegedAccessorError (L4)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\JAXBVersion.java (java, 544 bytes)
- **defs:** class JAXBVersion (L11), field_declaration "@@JAXB_VERSION@@"; (L13)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\ResponseAutomatConfigurationImpl.java (java, 15716 bytes)
- **defs:** class ResponseAutomatConfigurationImpl (L11), field_declaration = (L16), field_declaration schemaFragment; (L17), method PRIMARY_INTERFACE_CLASS (L19), method ____jaxb_ri____getNamespaceURI (L23), method ____jaxb_ri____getLocalName (L27), method @Override (L31), method @Override (L36)
- **imports (0):** _none_
- **calls (20):** context, deserialize, enterAttribute, enterElement, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText, serializeAttributes, serializeBody, serializeURIs, spawnHandlerFromEnterAttribute, spawnHandlerFromEnterElement, spawnHandlerFromLeaveAttribute, spawnHandlerFromLeaveElement, spawnHandlerFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\AbstractUnmarshallingEventHandlerImpl.java (java, 13805 bytes)
- **defs:** class UnmarshallingEventHandler (L37), constructor_declaration AbstractUnmarshallingEventHandlerImpl (L39), field_declaration context; (L45), field_declaration stateTextTypes; (L51), method enterElement (L59), method leaveElement (L62), method text (L65), method handleText (L85)
- **imports (11):** com.sun.xml.bind.JAXBAssertionError, com.sun.xml.bind.unmarshaller.Messages, java.util.StringTokenizer, javax.xml.bind.Element, javax.xml.bind.ParseConversionEvent, javax.xml.bind.ValidationEvent, javax.xml.bind.helpers.ParseConversionEventImpl, javax.xml.bind.helpers.ValidationEventImpl, javax.xml.bind.helpers.ValidationEventLocatorImpl, org.xml.sax.Attributes, org.xml.sax.SAXException
- **calls (29):** Messages, child, clazz, context, createUnmarshaller, dump, e, enterAttribute, enterElement, handleText, isListState, leaveAttribute, leaveElement, println, replace, reportError, spawnChild, stateTextTypes, text, tokens, trim, ueh, unexpectedEnterAttribute, unexpectedEnterElement, unexpectedLeaveAttribute, unexpectedLeaveElement, unexpectedText, unm

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\ResponseAutomatConfigurationTypeImpl.java (java, 97492 bytes)
- **defs:** class validation.testtool.ResponseAutomat.configuration.jaxb_generated.impl.runtime.ValidatableObject (L11), field_declaration _Message; (L14), field_declaration = (L15), field_declaration schemaFragment; (L16), method PRIMARY_INTERFACE_CLASS (L18), method _getMessage (L22), method getMessage (L29), method createUnmarshaller (L33)
- **imports (0):** _none_
- **calls (38):** _Message, _RequestDataEntity, _ResponseDataEntity, _getMessage, _getRequestDataEntity, _getResponseDataEntity, add, collapse, context, deserialize, eatText1, eatText2, eatText3, enterAttribute, enterElement, handleParseConversionException, handlePrintConversionException, handleUnexpectedTextException, installHook, leaveAttribute, leaveElement, parseBoolean, printBoolean, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText, serializeAttributes, serializeBody, serializeURIs, spawnChildFromEnterAttribute, spawnChildFromEnterElement, spawnChildFromLeaveAttribute, spawnChildFromLeaveElement, spawnChildFromText, spawnHandlerFromEnterAttribute, text

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\ContentHandlerAdaptor.java (java, 3867 bytes)
- **defs:** class ContentHandler (L24), field_declaration ArrayList (L27), field_declaration serializer; (L30), field_declaration StringBuffer (L32), constructor_declaration ContentHandlerAdaptor (L35), method startDocument (L41), method endDocument (L45), method startPrefixMapping (L48)
- **imports (5):** java.util.ArrayList, org.xml.sax.Attributes, org.xml.sax.ContentHandler, org.xml.sax.Locator, org.xml.sax.SAXException
- **calls (8):** atts, declareNamespace, flushText, prefix, prefixMap, qname, serializer, text

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\Discarder.java (java, 1673 bytes)
- **defs:** class UnmarshallingEventHandler (L19), field_declaration context; (L21), field_declaration 0; (L24), constructor_declaration Discarder (L27), method enterAttribute (L31), method enterElement (L34), method leaveAttribute (L38), method leaveElement (L41)
- **imports (2):** org.xml.sax.Attributes, org.xml.sax.SAXException
- **calls (1):** context

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\DefaultJAXBContextImpl.java (java, 6092 bytes)
- **defs:** class JAXBContext (L28), field_declaration null; (L36), constructor_declaration DefaultJAXBContextImpl (L44), constructor_declaration DefaultJAXBContextImpl (L58), method getGrammarInfo (L62), field_declaration null; (L71), method getGrammar (L76), method @Override (L96)
- **imports (9):** com.sun.xml.bind.DatatypeConverterImpl, com.sun.xml.bind.Messages, javax.xml.bind.DatatypeConverter, javax.xml.bind.JAXBContext, javax.xml.bind.JAXBException, javax.xml.bind.Marshaller, javax.xml.bind.PropertyException, javax.xml.bind.Unmarshaller, javax.xml.bind.Validator
- **calls (5):** DatatypeConverter, GrammarInfoFacade, Messages, c, gi

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\GrammarInfo.java (java, 3046 bytes)
- **defs:** interface_declaration GrammarInfo (L20), method createUnmarshaller (L35), method getRootElement (L44), method getProbePoints (L52), method recognize (L65), method getDefaultImplementation (L77), method getGrammar (L83), method castToXMLSerializable (L86)
- **imports (1):** javax.xml.bind.JAXBException
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\ErrorHandlerAdaptor.java (java, 2895 bytes)
- **defs:** class ErrorHandler (L27), field_declaration host; (L30), field_declaration locator; (L34), constructor_declaration ErrorHandlerAdaptor (L36), method error (L42), method warning (L48), method fatalError (L54), method propagateEvent (L60)
- **imports (7):** com.sun.xml.bind.validator.Locator, javax.xml.bind.ValidationEvent, javax.xml.bind.ValidationEventLocator, javax.xml.bind.helpers.ValidationEventImpl, org.xml.sax.ErrorHandler, org.xml.sax.SAXException, org.xml.sax.SAXParseException
- **calls (5):** host, locator, propagateEvent, saxException, ve

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\GrammarInfoFacade.java (java, 11277 bytes)
- **defs:** class GrammarInfo (L26), field_declaration null; (L28), constructor_declaration GrammarInfoFacade (L32), method createUnmarshaller (L42), method getRootElement (L55), method recognize (L68), method getProbePoints (L81), method detectRootElementCollisions (L101)
- **imports (7):** com.sun.xml.bind.GrammarImpl, com.sun.xml.bind.Messages, com.sun.xml.bind.ProxyGroup, java.util.ArrayList, java.util.StringTokenizer, javax.xml.bind.JAXBContext, javax.xml.bind.JAXBException
- **calls (29):** Class, Messages, ProxyGroup, c, castToValidatableObject, castToXMLSerializable, connect, createUnmarshaller, detectRootElementCollisions, e, g1, g2, get, getDefaultImplementation, getField, getGrammar, getName, getProbePoints, getRootElement, getVersion, gis, jaxbBersionClass, newInstance, pool, probePointList, recognize, st, union, version

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\GrammarInfoImpl.java (java, 6459 bytes)
- **defs:** class GrammarInfo (L30), field_declaration rootTagMap; (L36), field_declaration objectFactoryClass; (L41), field_declaration defaultImplementationMap; (L48), field_declaration classLoader; (L53), constructor_declaration GrammarInfoImpl (L55), method lookupRootMap (L68), method getRootElement (L82)
- **imports (9):** com.sun.xml.bind.Messages, java.io.InputStream, java.io.ObjectInputStream, java.util.ArrayList, java.util.Iterator, java.util.List, java.util.Map, javax.xml.bind.JAXBException, javax.xml.namespace.QName
- **calls (19):** Class, Messages, createUnmarshaller, defaultImplementationMap, e, g, getDefaultImplementation, getRootElement, impl, iterator, itr, lookupRootMap, name, objectFactoryClass, ois, qn, r, replace, rootTagMap

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\InterningUnmarshallerHandler.java (java, 1390 bytes)
- **defs:** class SAXUnmarshallerHandler (L24), field_declaration core; (L26), constructor_declaration InterningUnmarshallerHandler (L28), method handleEvent (L34), method getResult (L38)
- **imports (4):** com.sun.xml.bind.unmarshaller.InterningXMLReader, javax.xml.bind.JAXBException, javax.xml.bind.ValidationEvent, org.xml.sax.SAXException
- **calls (2):** core, setContentHandler

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\MarshallerImpl.java (java, 10799 bytes)
- **defs:** class AbstractMarshallerImpl (L56), field_declaration "; (L59), field_declaration null; (L62), field_declaration null; (L65), field_declaration true; (L68), field_declaration header=null; (L71), field_declaration context; (L74), constructor_declaration MarshallerImpl (L76)
- **imports (36):** com.sun.xml.bind.DatatypeConverterImpl, com.sun.xml.bind.JAXBAssertionError, com.sun.xml.bind.marshaller.CharacterEscapeHandler, com.sun.xml.bind.marshaller.DataWriter, com.sun.xml.bind.marshaller.DumbEscapeHandler, com.sun.xml.bind.marshaller.Messages, com.sun.xml.bind.marshaller.MinimumEscapeHandler, com.sun.xml.bind.marshaller.NamespacePrefixMapper, com.sun.xml.bind.marshaller.NioEscapeHandler, com.sun.xml.bind.marshaller.SAX2DOMEx, com.sun.xml.bind.marshaller.SchemaLocationFilter, com.sun.xml.bind.marshaller.XMLWriter, java.io.BufferedWriter, java.io.FileOutputStream, java.io.IOException, java.io.OutputStream, java.io.OutputStreamWriter, java.io.UnsupportedEncodingException, java.io.Writer, javax.xml.bind.DatatypeConverter, javax.xml.bind.JAXBException, javax.xml.bind.MarshalException, javax.xml.bind.PropertyException, javax.xml.bind.helpers.AbstractMarshallerImpl, javax.xml.parsers.DocumentBuilder, javax.xml.parsers.DocumentBuilderFactory, javax.xml.parsers.ParserConfigurationException, javax.xml.transform.Result, javax.xml.transform.dom.DOMResult, javax.xml.transform.sax.SAXResult, javax.xml.transform.stream.StreamResult, org.w3c.dom.Document, org.w3c.dom.Node, org.xml.sax.ContentHandler, org.xml.sax.SAXException, org.xml.sax.helpers.LocatorImpl
- **calls (34):** DatatypeConverter, DocumentBuilderFactory, ENCODING_HANDLER, INDENT_STRING, Messages, PREFIX_MAPPER, XMLDECLARATION, XML_HEADERS, booleanValue, castToXMLSerializable, context, createEscapeHandler, createWriter, d, db, dbf, encoding, fileURL, getEncoding, getHandler, getJavaEncoding, getNoNSSchemaLocation, getNode, getProperty, getSchemaLocation, indexOf, isFormattedOutput, serializer, setNode, setProperty, sr, writer, xw

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\MSVValidator.java (java, 16700 bytes)
- **defs:** class IDContextProvider2 (L36), field_declaration acceptor; (L39), field_declaration context; (L42), field_declaration target; (L45), field_declaration jaxbContext; (L47), field_declaration LightStack (L55), method getNamespaceContext (L57), constructor_declaration MSVValidator (L64)
- **imports (17):** com.sun.msv.grammar.IDContextProvider2, com.sun.msv.util.LightStack, com.sun.msv.util.StartTagInfo, com.sun.msv.util.StringRef, com.sun.msv.verifier.Acceptor, com.sun.msv.verifier.regexp.StringToken, com.sun.xml.bind.JAXBAssertionError, com.sun.xml.bind.JAXBObject, com.sun.xml.bind.RIElement, com.sun.xml.bind.marshaller.IdentifiableObject, com.sun.xml.bind.serializer.AbortSerializationException, com.sun.xml.bind.serializer.Util, com.sun.xml.bind.validator.Messages, javax.xml.bind.ValidationEvent, org.relaxng.datatype.Datatype, org.xml.sax.SAXException, org.xml.sax.helpers.AttributesImpl
- **calls (28):** Messages, Util, _validate, acceptor, buf, castToValidatableObject, child, childAsAttributeBody, childAsElementBody, context, createAcceptor, endAttributes, endElement, endNamespaceDecls, getName, getNamespaceURI, intfName, jaxbContext, reportError, reportMissingObjectError, rie, stack, startElement, target, text, value, vo, writePendingText

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\NamespaceContext2.java (java, 2466 bytes)
- **defs:** interface_declaration NamespaceContext (L23), method declareNamespace (L58)
- **imports (1):** javax.xml.namespace.NamespaceContext
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\NamespaceContextImpl.java (java, 10791 bytes)
- **defs:** class NamespaceContext2 (L33), field_declaration 1; (L39), field_declaration NamespaceSupport (L44), field_declaration inCollectingMode; (L49), field_declaration prefixMapper; (L52), field_declaration HashMap (L60), field_declaration HashMap (L62), constructor_declaration NamespaceContextImpl (L65)
- **imports (10):** com.sun.xml.bind.marshaller.NamespacePrefixMapper, com.sun.xml.bind.marshaller.NamespaceSupport, java.util.Enumeration, java.util.HashMap, java.util.HashSet, java.util.Iterator, java.util.Map, java.util.Set, javax.xml.XMLConstants, org.xml.sax.SAXException
- **calls (15):** callback, declareNamespace, decls, e, equals, existingUri, iterator, itr, namespaceUri, nss, prefix, prefixMapper, reverseDecls, s, uri

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\PrefixCallback.java (java, 570 bytes)
- **defs:** interface_declaration PrefixCallback (L10), method onPrefixMapping (L12)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\SAXMarshaller.java (java, 15996 bytes)
- **defs:** class XMLSerializer (L41), field_declaration AttributesImpl (L47), field_declaration writer; (L50), field_declaration owner; (L53), field_declaration HashSet (L56), field_declaration HashSet (L59), field_declaration currentTarget; (L62), constructor_declaration SAXMarshaller (L68)
- **imports (18):** com.sun.xml.bind.JAXBAssertionError, com.sun.xml.bind.JAXBObject, com.sun.xml.bind.marshaller.IdentifiableObject, com.sun.xml.bind.marshaller.Messages, com.sun.xml.bind.marshaller.NamespacePrefixMapper, com.sun.xml.bind.serializer.AbortSerializationException, com.sun.xml.bind.serializer.Util, java.util.HashSet, java.util.Iterator, java.util.Set, javax.xml.bind.JAXBException, javax.xml.bind.ValidationEvent, javax.xml.bind.ValidationEventHandler, javax.xml.bind.helpers.NotIdentifiableEventImpl, javax.xml.bind.helpers.ValidationEventLocatorImpl, org.xml.sax.ContentHandler, org.xml.sax.SAXException, org.xml.sax.helpers.AttributesImpl
- **calls (33):** Messages, System, Util, _assert, attNamespaceUri, attributes, castToXMLSerializable, getCurrentElementLocal, getCurrentElementUri, getGrammarInfo, getPreDeclaredNamespaceUris, handler, idReferencedObjects, itr, namespaceUri, nsContext, o, obj, objectsWithId, owner, popElement, prefix, pushElement, reportError, reportMissingObjectError, serializeAttributes, serializeBody, serializeURIs, textBuf, toCharArray, ve, writePendingText, writer

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\SAXUnmarshallerHandler.java (java, 1474 bytes)
- **defs:** interface_declaration UnmarshallerHandler (L26), method handleEvent (L38)
- **imports (3):** javax.xml.bind.UnmarshallerHandler, javax.xml.bind.ValidationEvent, org.xml.sax.SAXException
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\SAXUnmarshallerHandlerImpl.java (java, 19777 bytes)
- **defs:** class SAXUnmarshallerHandlerImpl (L41), field_declaration true; (L52), constructor_declaration SAXUnmarshallerHandlerImpl (L56), field_declaration grammarInfo; (L62), method getGrammarInfo (L63), method shouldCollectText (L68), method startDocument (L72), method endDocument (L85)
- **imports (18):** com.sun.xml.bind.JAXBAssertionError, com.sun.xml.bind.unmarshaller.Messages, com.sun.xml.bind.unmarshaller.Tracer, com.sun.xml.bind.util.AttributesImpl, java.util.ArrayList, java.util.Collections, java.util.Hashtable, java.util.Iterator, java.util.List, javax.xml.XMLConstants, javax.xml.bind.JAXBException, javax.xml.bind.UnmarshalException, javax.xml.bind.ValidationEvent, javax.xml.bind.ValidationEventHandler, org.xml.sax.Attributes, org.xml.sax.Locator, org.xml.sax.SAXException, org.xml.sax.SAXParseException
- **calls (48):** Collections, Messages, System, a, alocal, aqname, atts, avalue, buffer, characters, computeExpectedRootElements, consumeText, enterAttribute, enterElement, equals, event, eventHandler, getAllPrefixesInList, getCurrentHandler, getIndexFast, getLocator, getNamespaceURI, getPrefixList, grammarInfo, idmap, iterator, leaveAttribute, leaveChild, leaveElement, length, local, owner, parent, prefix, processText, pushContentHandler, qname, r, resolveNamespacePrefix, run, runPatchers, shouldCollectText, startPrefixMapping, text, unmarshaller, uri, v

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\UnmarshallableObject.java (java, 795 bytes)
- **defs:** interface_declaration UnmarshallableObject (L17), method createUnmarshaller (L22)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\UnmarshallerImpl.java (java, 6886 bytes)
- **defs:** class AbstractUnmarshallerImpl (L42), field_declaration null; (L45), field_declaration grammarInfo; (L47), constructor_declaration UnmarshallerImpl (L49), method @Override (L58), method getUnmarshallerHandler (L67), method createUnmarshallerHandler (L95), method @Override (L118)
- **imports (18):** com.sun.xml.bind.DatatypeConverterImpl, com.sun.xml.bind.unmarshaller.DOMScanner, com.sun.xml.bind.unmarshaller.InterningXMLReader, com.sun.xml.bind.validator.DOMLocator, com.sun.xml.bind.validator.Locator, com.sun.xml.bind.validator.SAXLocator, java.io.IOException, javax.xml.bind.DatatypeConverter, javax.xml.bind.JAXBException, javax.xml.bind.UnmarshallerHandler, javax.xml.bind.helpers.AbstractUnmarshallerImpl, org.w3c.dom.Document, org.w3c.dom.Element, org.w3c.dom.Node, org.xml.sax.InputSource, org.xml.sax.SAXException, org.xml.sax.XMLReader, org.xml.sax.helpers.DefaultHandler
- **calls (13):** DatatypeConverter, InterningXMLReader, ValidatingUnmarshaller, context, createUnmarshalException, createUnmarshallerHandler, e, getDocumentElement, handler, isValidating, reader, scanner, setValidating

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\UnmarshallingContext.java (java, 7280 bytes)
- **defs:** interface_declaration NamespaceContext (L34), method getGrammarInfo (L37), method pushContentHandler (L51), method popContentHandler (L61), method getCurrentHandler (L66), method getNewlyDeclaredPrefixes (L78), method getAllDeclaredPrefixes (L87), method pushAttributes (L99)
- **imports (6):** com.sun.xml.bind.unmarshaller.Tracer, javax.xml.bind.ValidationEvent, javax.xml.namespace.NamespaceContext, org.xml.sax.Attributes, org.xml.sax.Locator, org.xml.sax.SAXException
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\UnmarshallingEventHandler.java (java, 1676 bytes)
- **defs:** interface_declaration UnmarshallingEventHandler (L26), method owner (L32), method enterElement (L37), method leaveElement (L38), method text (L39), method enterAttribute (L40), method leaveAttribute (L41), method leaveChild (L42)
- **imports (2):** org.xml.sax.Attributes, org.xml.sax.SAXException
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\Util.java (java, 2797 bytes)
- **defs:** class Util (L26), method handlePrintConversionException (L30), method handleTypeMismatchError (L53), method getUserFriendlyTypeName (L67)
- **imports (8):** com.sun.xml.bind.Messages, com.sun.xml.bind.serializer.AbortSerializationException, com.sun.xml.bind.util.ValidationEventLocatorExImpl, javax.xml.bind.ValidationEvent, javax.xml.bind.helpers.PrintConversionEventImpl, javax.xml.bind.helpers.ValidationEventImpl, javax.xml.bind.helpers.ValidationEventLocatorImpl, org.xml.sax.SAXException
- **calls (7):** Messages, e, getName, getPrimaryInterface, getUserFriendlyTypeName, o, serializer

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\UnmarshallingEventHandlerAdaptor.java (java, 4225 bytes)
- **defs:** class UnmarshallingEventHandler (L29), field_declaration context; (L31), field_declaration handler; (L34), constructor_declaration UnmarshallingEventHandlerAdaptor (L36), method owner (L50), field_declaration 0; (L56), method enterAttribute (L58), method enterElement (L61)
- **imports (6):** javax.xml.bind.ValidationEvent, javax.xml.bind.helpers.ValidationEventImpl, javax.xml.bind.helpers.ValidationEventLocatorImpl, org.xml.sax.Attributes, org.xml.sax.ContentHandler, org.xml.sax.SAXException
- **calls (7):** context, declarePrefixes, e, error, handler, s, undeclarePrefixes

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\ValidatableObject.java (java, 1015 bytes)
- **defs:** interface_declaration XMLSerializable (L16), method createRawValidator (L19), method getPrimaryInterface (L27)
- **imports (1):** com.sun.msv.verifier.DocumentDeclaration
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\ValidatingUnmarshaller.java (java, 3915 bytes)
- **defs:** class ForkContentHandler (L39), method create (L45), constructor_declaration ValidatingUnmarshaller (L60), method getResult (L68), method handleEvent (L72), field_declaration core; (L78), field_declaration AttributesImpl (L81), method @Override (L83)
- **imports (11):** com.sun.msv.grammar.Grammar, com.sun.msv.verifier.Verifier, com.sun.msv.verifier.VerifierFilter, com.sun.msv.verifier.regexp.REDocumentDeclaration, com.sun.xml.bind.validator.Locator, javax.xml.bind.JAXBException, javax.xml.bind.ValidationEvent, org.iso_relax.verifier.impl.ForkContentHandler, org.xml.sax.Attributes, org.xml.sax.SAXException, org.xml.sax.helpers.AttributesImpl
- **calls (7):** aLocal, aUri, atts, core, startElement, v, xsiLessAtts

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\ValidationContext.java (java, 6804 bytes)
- **defs:** class ValidationContext (L44), field_declaration jaxbContext; (L46), constructor_declaration ValidationContext (L51), field_declaration HashSet (L66), method validate (L72), field_declaration NamespaceContextImpl (L90), method getNamespaceContext (L92), field_declaration validateID; (L101)
- **imports (13):** com.sun.xml.bind.ProxyGroup, com.sun.xml.bind.serializer.AbortSerializationException, com.sun.xml.bind.validator.Messages, java.util.HashMap, java.util.HashSet, java.util.Iterator, java.util.Map, javax.xml.bind.ValidationEvent, javax.xml.bind.ValidationEventHandler, javax.xml.bind.helpers.NotIdentifiableEventImpl, javax.xml.bind.helpers.ValidationEventImpl, javax.xml.bind.helpers.ValidationEventLocatorImpl, org.xml.sax.SAXException
- **calls (15):** IDREFs, IDs, MSVValidator, Messages, ProxyGroup, castToValidatableObject, e, event, eventHandler, iterator, itr, jaxbContext, nestedException, reportEvent, validatedObjects

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\ValidatorImpl.java (java, 6318 bytes)
- **defs:** class Validator (L38), field_declaration = (L41), field_declaration jaxbContext; (L44), constructor_declaration ValidatorImpl (L46), class ValidationEventHandler (L57), method validateRoot (L89), method validate (L98), method validate (L107)
- **imports (10):** com.sun.xml.bind.DatatypeConverterImpl, com.sun.xml.bind.validator.Messages, javax.xml.bind.DatatypeConverter, javax.xml.bind.PropertyException, javax.xml.bind.ValidationEvent, javax.xml.bind.ValidationEventHandler, javax.xml.bind.ValidationException, javax.xml.bind.Validator, javax.xml.bind.helpers.DefaultValidationEventHandler, org.xml.sax.SAXException
- **calls (9):** DatatypeConverter, Messages, castToValidatableObject, context, e, ei, jaxbContext, next, validate

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\XMLSerializable.java (java, 1234 bytes)
- **defs:** interface_declaration JAXBObject (L19), method serializeBody (L24), method serializeAttributes (L29), method serializeURIs (L35)
- **imports (2):** com.sun.xml.bind.JAXBObject, org.xml.sax.SAXException
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\impl\runtime\XMLSerializer.java (java, 7741 bytes)
- **defs:** interface_declaration XMLSerializer (L57), method reportError (L66), method startElement (L73), method endNamespaceDecls (L79), method endAttributes (L85), method endElement (L91), method text (L132), method startAttribute (L149)
- **imports (5):** com.sun.xml.bind.JAXBObject, com.sun.xml.bind.marshaller.IdentifiableObject, com.sun.xml.bind.serializer.AbortSerializationException, javax.xml.bind.ValidationEvent, org.xml.sax.SAXException
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\ResponseAutomatConfiguration.java (java, 3404 bytes)
- **defs:** interface_declaration ResponseAutomatConfiguration (L62)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\ObjectFactory.java (java, 9271 bytes)
- **defs:** class ObjectFactory (L26), field_declaration java.util.HashMap (L30), field_declaration java.util.HashMap (L31), field_declaration validation.testtool.ResponseAutomat.configuration.jaxb_generated.impl.ru (L32), field_declaration = (L33), constructor_declaration ObjectFactory (L49), method @Override (L63), method @Override (L83)
- **imports (0):** _none_
- **calls (5):** defaultImplementations, getProperty, newInstance, rootTagMap, setProperty

## JFXWfu\tst\validation\testtool\ResponseAutomat\configuration\jaxb_generated\ResponseAutomatConfigurationType.java (java, 15315 bytes)
- **defs:** interface_declaration ResponseAutomatConfigurationType (L60), method getMessage (L84), interface_declaration Message (L127), interface_declaration MessageType (L173)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\DescriptionOfContent.java (java, 1904 bytes)
- **defs:** interface_declaration DescriptionOfContent (L35)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\GenericDataEntity.java (java, 1435 bytes)
- **defs:** interface_declaration GenericDataEntity (L31)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\DescriptionOfContentType.java (java, 3840 bytes)
- **defs:** interface_declaration DescriptionOfContentType (L33), method getTypeOfSelection (L43), method setTypeOfSelection (L52), method getDebugFlag (L61), method setDebugFlag (L70), method getNumberOfDataEntities (L79), method setNumberOfDataEntities (L88), method getTypeOfRequest (L97)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\GenericDataEntityType.java (java, 1620 bytes)
- **defs:** interface_declaration GenericDataEntityType (L29), method getDataEntity (L39), method setDataEntity (L48)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\GenericMessageQuestionLogType.java (java, 13279 bytes)
- **defs:** interface_declaration GenericMessageQuestionLogType (L58), method getTransactionVersionInfo (L68), method setTransactionVersionInfo (L77), method getDatabaseSystemInfo (L86), method setDatabaseSystemInfo (L95), method getDescriptionOfContent (L105), method setDescriptionOfContent (L115), method getGenericDataEntity (L139)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\GenericMessageQuestionLog.java (java, 3335 bytes)
- **defs:** interface_declaration GenericMessageQuestionLog (L60)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\impl\DescriptionOfContentImpl.java (java, 19438 bytes)
- **defs:** class DescriptionOfContentImpl (L11), field_declaration = (L16), field_declaration schemaFragment; (L17), method PRIMARY_INTERFACE_CLASS (L19), method ____jaxb_ri____getNamespaceURI (L23), method ____jaxb_ri____getLocalName (L27), method @Override (L31), method @Override (L36)
- **imports (0):** _none_
- **calls (20):** context, deserialize, enterAttribute, enterElement, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText, serializeAttributes, serializeBody, serializeURIs, spawnHandlerFromEnterAttribute, spawnHandlerFromEnterElement, spawnHandlerFromLeaveAttribute, spawnHandlerFromLeaveElement, spawnHandlerFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\impl\GenericDataEntityImpl.java (java, 15744 bytes)
- **defs:** class GenericDataEntityImpl (L11), field_declaration = (L16), field_declaration schemaFragment; (L17), method PRIMARY_INTERFACE_CLASS (L19), method ____jaxb_ri____getNamespaceURI (L23), method ____jaxb_ri____getLocalName (L27), method @Override (L31), method @Override (L36)
- **imports (0):** _none_
- **calls (20):** context, deserialize, enterAttribute, enterElement, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText, serializeAttributes, serializeBody, serializeURIs, spawnHandlerFromEnterAttribute, spawnHandlerFromEnterElement, spawnHandlerFromLeaveAttribute, spawnHandlerFromLeaveElement, spawnHandlerFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\impl\DescriptionOfContentTypeImpl.java (java, 24976 bytes)
- **defs:** class validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.impl.runtime.ValidatableObject (L11), field_declaration _TypeOfSelection; (L14), field_declaration _DebugFlag; (L15), field_declaration _NumberOfDataEntities; (L16), field_declaration _TypeOfRequest; (L17), field_declaration _StatusOfRequest; (L18), field_declaration = (L19), field_declaration schemaFragment; (L20)
- **imports (0):** _none_
- **calls (19):** context, deserialize, eatText1, eatText2, eatText3, eatText4, eatText5, enterAttribute, enterElement, handleParseConversionException, handlePrintConversionException, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\impl\GenericDataEntityTypeImpl.java (java, 13900 bytes)
- **defs:** class validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.impl.runtime.ValidatableObject (L11), field_declaration _DataEntity; (L14), field_declaration = (L15), field_declaration schemaFragment; (L16), method PRIMARY_INTERFACE_CLASS (L18), method getDataEntity (L22), method setDataEntity (L26), method createUnmarshaller (L30)
- **imports (0):** _none_
- **calls (15):** context, deserialize, eatText1, enterAttribute, enterElement, handleParseConversionException, handlePrintConversionException, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\impl\GenericMessageQuestionLogImpl.java (java, 119327 bytes)
- **defs:** class GenericMessageQuestionLogImpl (L11), field_declaration = (L16), field_declaration schemaFragment; (L17), method PRIMARY_INTERFACE_CLASS (L19), method ____jaxb_ri____getNamespaceURI (L23), method ____jaxb_ri____getLocalName (L27), method @Override (L31), method @Override (L36)
- **imports (0):** _none_
- **calls (16):** context, deserializeCompressed, enterAttribute, enterElement, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText, serializeAttributes, serializeBody, serializeURIs, spawnHandlerFromEnterElement

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\impl\JAXBVersion.java (java, 565 bytes)
- **defs:** class JAXBVersion (L11), field_declaration "@@JAXB_VERSION@@"; (L13)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\ObjectFactory.java (java, 11396 bytes)
- **defs:** class ObjectFactory (L26), field_declaration java.util.HashMap (L30), field_declaration java.util.HashMap (L31), field_declaration validation.testtool.ResponseAutomat.messages.Generi (L32), field_declaration = (L33), constructor_declaration ObjectFactory (L53), method @Override (L67), method @Override (L87)
- **imports (0):** _none_
- **calls (5):** defaultImplementations, getProperty, newInstance, rootTagMap, setProperty

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageQuestionLog\jaxb_generated\impl\GenericMessageQuestionLogTypeImpl.java (java, 189477 bytes)
- **defs:** class validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.impl.runtime.ValidatableObject (L11), field_declaration _TransactionVersionInfo; (L14), field_declaration _DatabaseSystemInfo; (L15), field_declaration _DescriptionOfContent; (L16), field_declaration _GenericDataEntity; (L17), field_declaration = (L18), field_declaration schemaFragment; (L19), method PRIMARY_INTERFACE_CLASS (L21)
- **imports (0):** _none_
- **calls (28):** _GenericDataEntity, _getGenericDataEntity, add, context, deserialize, deserializeCompressed, eatText1, eatText2, eatText3, eatText4, eatText5, enterAttribute, enterElement, handleParseConversionException, handlePrintConversionException, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText, spawnChildFromEnterAttribute, spawnChildFromEnterElement, spawnChildFromLeaveAttribute, spawnChildFromLeaveElement, spawnChildFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\AnyType.java (java, 1723 bytes)
- **defs:** interface_declaration AnyType (L29), method getContent (L54)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\DescriptionOfContentType.java (java, 3840 bytes)
- **defs:** interface_declaration DescriptionOfContentType (L33), method getTypeOfSelection (L43), method setTypeOfSelection (L52), method getDebugFlag (L61), method setDebugFlag (L70), method getNumberOfDataEntities (L79), method setNumberOfDataEntities (L88), method getTypeOfRequest (L97)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\DescriptionOfContent.java (java, 1904 bytes)
- **defs:** interface_declaration DescriptionOfContent (L35)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\GenericDataEntity.java (java, 1435 bytes)
- **defs:** interface_declaration GenericDataEntity (L31)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\GenericDataEntityType.java (java, 1620 bytes)
- **defs:** interface_declaration GenericDataEntityType (L29), method getDataEntity (L39), method setDataEntity (L48)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\GenericMessageResponseLogType.java (java, 30125 bytes)
- **defs:** interface_declaration GenericMessageResponseLogType (L99), method getErrorGroup (L109), method setErrorGroup (L118), method getAnswerGroup (L127), method setAnswerGroup (L136), interface_declaration AnswerGroupType (L157), interface_declaration ErrorGroupType (L272)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\GenericMessageResponseLog.java (java, 5808 bytes)
- **defs:** interface_declaration GenericMessageResponseLog (L101)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\impl\AnyTypeImpl.java (java, 13954 bytes)
- **defs:** class validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.impl.runtime.ValidatableObject (L11), field_declaration _Content; (L14), field_declaration = (L15), field_declaration schemaFragment; (L16), method PRIMARY_INTERFACE_CLASS (L18), method _getContent (L22), method getContent (L29), method createUnmarshaller (L33)
- **imports (0):** _none_
- **calls (19):** _Content, _getContent, add, context, deserialize, eatText1, enterAttribute, enterElement, handleParseConversionException, handlePrintConversionException, handleTypeMismatchError, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, spawnWildcard

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\impl\DescriptionOfContentImpl.java (java, 19476 bytes)
- **defs:** class DescriptionOfContentImpl (L11), field_declaration = (L16), field_declaration schemaFragment; (L17), method PRIMARY_INTERFACE_CLASS (L19), method ____jaxb_ri____getNamespaceURI (L23), method ____jaxb_ri____getLocalName (L27), method @Override (L31), method @Override (L36)
- **imports (0):** _none_
- **calls (20):** context, deserialize, enterAttribute, enterElement, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText, serializeAttributes, serializeBody, serializeURIs, spawnHandlerFromEnterAttribute, spawnHandlerFromEnterElement, spawnHandlerFromLeaveAttribute, spawnHandlerFromLeaveElement, spawnHandlerFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\impl\DescriptionOfContentTypeImpl.java (java, 25014 bytes)
- **defs:** class validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.impl.runtime.ValidatableObject (L11), field_declaration _TypeOfSelection; (L14), field_declaration _DebugFlag; (L15), field_declaration _NumberOfDataEntities; (L16), field_declaration _TypeOfRequest; (L17), field_declaration _StatusOfRequest; (L18), field_declaration = (L19), field_declaration schemaFragment; (L20)
- **imports (0):** _none_
- **calls (19):** context, deserialize, eatText1, eatText2, eatText3, eatText4, eatText5, enterAttribute, enterElement, handleParseConversionException, handlePrintConversionException, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\impl\GenericDataEntityImpl.java (java, 15782 bytes)
- **defs:** class GenericDataEntityImpl (L11), field_declaration = (L16), field_declaration schemaFragment; (L17), method PRIMARY_INTERFACE_CLASS (L19), method ____jaxb_ri____getNamespaceURI (L23), method ____jaxb_ri____getLocalName (L27), method @Override (L31), method @Override (L36)
- **imports (0):** _none_
- **calls (20):** context, deserialize, enterAttribute, enterElement, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText, serializeAttributes, serializeBody, serializeURIs, spawnHandlerFromEnterAttribute, spawnHandlerFromEnterElement, spawnHandlerFromLeaveAttribute, spawnHandlerFromLeaveElement, spawnHandlerFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\impl\GenericMessageResponseLogImpl.java (java, 17794 bytes)
- **defs:** class GenericMessageResponseLogImpl (L11), field_declaration = (L16), field_declaration schemaFragment; (L17), method PRIMARY_INTERFACE_CLASS (L19), method ____jaxb_ri____getNamespaceURI (L23), method ____jaxb_ri____getLocalName (L27), method @Override (L31), method @Override (L36)
- **imports (0):** _none_
- **calls (20):** context, deserialize, enterAttribute, enterElement, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText, serializeAttributes, serializeBody, serializeURIs, spawnHandlerFromEnterAttribute, spawnHandlerFromEnterElement, spawnHandlerFromLeaveAttribute, spawnHandlerFromLeaveElement, spawnHandlerFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\impl\GenericDataEntityTypeImpl.java (java, 13938 bytes)
- **defs:** class validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.impl.runtime.ValidatableObject (L11), field_declaration _DataEntity; (L14), field_declaration = (L15), field_declaration schemaFragment; (L16), method PRIMARY_INTERFACE_CLASS (L18), method getDataEntity (L22), method setDataEntity (L26), method createUnmarshaller (L30)
- **imports (0):** _none_
- **calls (15):** context, deserialize, eatText1, enterAttribute, enterElement, handleParseConversionException, handlePrintConversionException, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\impl\JAXBVersion.java (java, 565 bytes)
- **defs:** class JAXBVersion (L11), field_declaration "@@JAXB_VERSION@@"; (L13)
- **imports (0):** _none_
- **calls (0):** _none_

## JFXWfu\tst\validation\testtool\ResponseAutomat\QuestionLogFactory.java (java, 4134 bytes)
- **defs:** class QuestionLogFactory (L17), field_declaration null; (L20), method getInstance (L22), method createGenericMessageQuestionLog (L29)
- **imports (12):** com.amadeus.farexpert.fwk.api.Application, com.amadeus.farexpert.fwk.api.ISessionInfo, validation.testtool.ResponseAutomat.DEQuestion, validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.DescriptionOfContent, validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.GenericDataEntity, validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.GenericMessageQuestionLog, validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.GenericMessageQuestionLogType.DatabaseSystemInfoType, validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.impl.DescriptionOfContentImpl, validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.impl.GenericDataEntityImpl, validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.impl.GenericMessageQuestionLogImpl, validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.impl.GenericMessageQuestionLogTypeImpl.DatabaseSystemInfoTypeImpl, validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.impl.GenericMessageQuestionLogTypeImpl.TransactionVersionInfoTypeImpl
- **calls (10):** Application, add, getISessionInfo, theDatabaseSystemInfoType, theDescriptionOfContent, theGenericDataEntity, theGenericMessageQuestionLog, theProfile, theQuestion, theTransactionVersionInfoType

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\ObjectFactory.java (java, 17528 bytes)
- **defs:** class ObjectFactory (L26), field_declaration java.util.HashMap (L30), field_declaration java.util.HashMap (L31), field_declaration validation.testtool.ResponseAutomat.messages.Generi (L32), field_declaration = (L33), constructor_declaration ObjectFactory (L59), method @Override (L73), method @Override (L93)
- **imports (0):** _none_
- **calls (5):** defaultImplementations, getProperty, newInstance, rootTagMap, setProperty

## JFXWfu\tst\validation\testtool\ResponseAutomat\messages\GenericMessageResponseLog\jaxb_generated\impl\GenericMessageResponseLogTypeImpl.java (java, 276171 bytes)
- **defs:** class validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.impl.runtime.ValidatableObject (L11), field_declaration _ErrorGroup; (L14), field_declaration _AnswerGroup; (L15), field_declaration = (L16), field_declaration schemaFragment; (L17), method PRIMARY_INTERFACE_CLASS (L19), method getErrorGroup (L23), method setErrorGroup (L27)
- **imports (0):** _none_
- **calls (38):** _FreeText, _GenericDataEntity, _getFreeText, _getGenericDataEntity, add, context, deserialize, deserializeCompressed, eatText1, eatText2, eatText3, eatText4, eatText5, enterAttribute, enterElement, handleParseConversionException, handlePrintConversionException, handleUnexpectedTextException, leaveAttribute, leaveElement, revertToParentFromEnterAttribute, revertToParentFromEnterElement, revertToParentFromLeaveAttribute, revertToParentFromLeaveElement, revertToParentFromText, serializeAttributes, serializeBody, serializeURIs, spawnChildFromEnterAttribute, spawnChildFromEnterElement, spawnChildFromLeaveAttribute, spawnChildFromLeaveElement, spawnChildFromText, spawnHandlerFromEnterAttribute, spawnHandlerFromEnterElement, spawnHandlerFromLeaveAttribute, spawnHandlerFromLeaveElement, spawnHandlerFromText

## JFXWfu\tst\validation\testtool\ResponseAutomat\ResponseAutomat.java (java, 9613 bytes)
- **defs:** class IDECommunicationInteface (L25), field_declaration null; (L28), field_declaration "tst/validation/data/TestData.xml"; (L31), field_declaration null; (L32), constructor_declaration ResponseAutomat (L35), method getInstanceOf (L40), method generateResponse (L47), method logRequestMessage (L81)
- **imports (17):** com.amadeus.farexpert.fwk.api.conversation.ConversationException, com.amadeus.farexpert.fwk.api.dataentity.IDECommunicationInteface, com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, java.io.FileInputStream, java.io.IOException, java.text.DecimalFormat, java.util.ArrayList, java.util.Iterator, java.util.List, javax.xml.bind.JAXBContext, javax.xml.bind.JAXBException, javax.xml.bind.Unmarshaller, test.DummyDEResponse, validation.testtool.ResponseAutomat.configuration.jaxb_generated.ResponseAutomatConfiguration, validation.testtool.ResponseAutomat.configuration.jaxb_generated.ResponseAutomatConfigurationType.Message, validation.testtool.ResponseAutomat.configuration.jaxb_generated.ResponseAutomatConfigurationType.MessageType.RequestType, validation.testtool.ResponseAutomat.configuration.jaxb_generated.ResponseAutomatConfigurationType.MessageType.RequestType.RequestDataEntityType
- **calls (28):** DummyDEResponse, JAXBContext, ResponseAutomatLogger, doGenerateResponse, equals, equalsIgnoreCase, generateResponse, get, ioe, je, loadTestData, logRequestMessage, logResponseMessage, myMessagesIterator, myResponseAutomatConfiguration, println, size, theCurrentMessage, theCurrentReq, theDecimalFormat, theJAXBXontext, theMatchingMessage, theMessages, theQuery, theReqType, theRequest, theResDataEntity, theUnmarshaller

## JFXWfu\tst\validation\testtool\ResponseAutomat\ResponseAutomatLogger.java (java, 3091 bytes)
- **defs:** class ResponseAutomatLogger (L17), field_declaration null; (L20), field_declaration null; (L21), field_declaration null; (L24), field_declaration null; (L25), field_declaration "tst/validation/results/TestResult.xml"; (L28), field_declaration theLogFile; (L29), field_declaration ; (L32)
- **imports (9):** com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, java.io.FileOutputStream, java.io.IOException, javax.xml.bind.JAXBContext, javax.xml.bind.JAXBException, javax.xml.bind.Marshaller, validation.testtool.ResponseAutomat.DEQuestion, validation.testtool.ResponseAutomat.messages.GenericMessageQuestionLog.jaxb_generated.GenericMessageQuestionLog, validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.GenericMessageResponseLog
- **calls (11):** JAXBContext, QuestionLogFactory, ResponseLogFactory, createGenericMessageQuestionLog, createGenericMessageResponseLog, ioe, je, myJAXBContextQuestion, myJAXBContextResponse, myMarshallerQuestion, myMarshallerResponse

## JFXWfu\tst\validation\testtool\ResponseAutomat\ResponseLogFactory.java (java, 5587 bytes)
- **defs:** class ResponseLogFactory (L16), field_declaration null; (L19), method getInstance (L21), method createGenericMessageResponseLog (L29)
- **imports (10):** com.amadeus.farexpert.fwk.api.dataentity.IDEResponse, validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.DescriptionOfContent, validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.GenericDataEntity, validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.GenericMessageResponseLog, validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.impl.DescriptionOfContentImpl, validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.impl.GenericDataEntityImpl, validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.impl.GenericMessageResponseLogImpl, validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.impl.GenericMessageResponseLogTypeImpl.AnswerGroupTypeImpl, validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.impl.GenericMessageResponseLogTypeImpl.ErrorGroupTypeImpl, validation.testtool.ResponseAutomat.messages.GenericMessageResponseLog.jaxb_generated.impl.GenericMessageResponseLogTypeImpl.ErrorGroupTypeImpl.ErrorCodeTypeTypeImpl
- **calls (6):** add, theAnswerGroup, theDescriptionOfContent, theGenericDataEntity, theGenericMessageResponseLog, theResponse

## JFXWfv\src\main\java\com\amadeus\farexpert\txn\wfv\WfvTransaction.java (java, 8952 bytes)
- **defs:** class implements (L48), field_declaration module"; (L55), field_declaration "com/amadeus/farexpert/txn/wfv/resources/"; (L57), field_declaration myTxnInstance; (L66), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L67), constructor_declaration WfvTransaction (L73), method getErrorDataEntityAdapter (L78), method launchNewFlow (L85)
- **imports (19):** com.amadeus.farexpert.IValKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.fareservices.facade.FareKeys, com.amadeus.farexpert.product.fareservices.gui.container.FareSelectionContainer, com.amadeus.farexpert.txn.wfv.facade.WfvFacade, com.amadeus.farexpert.txn.wfv.facade.WfvKeys, com.amadeus.farexpert.txn.wfv.gui.container.WfvDisplayContainer, com.amadeus.farexpert.txn.wfv.gui.container.WfvUpdateContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.UIManager
- **calls (15):** BundleManager, Log, UIManager, WfvTransaction, aTxn, addActionListener, addComponentHelp, addFlow, ex, getClass, getName, initNonGraphical, launchNewFlow, myTxnInstance, theWorkflow

## JFXWfv\src\test\java\TestWfv.java (java, 3276 bytes)
- **defs:** class TestWfv (L9), field_declaration "FUNC"; (L11), field_declaration "FR"; (L12), field_declaration "TNCE1A01AD"; (L13), field_declaration "DEVFQT"; (L14), field_declaration "QUAL"; (L16), field_declaration "FR"; (L17), field_declaration "TNCE1A01AD"; (L18)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWfx\src\main\java\com\amadeus\farexpert\txn\wfx\FXGuiConfig.java (java, 31608 bytes)
- **defs:** class FXGuiConfig (L41), field_declaration "GuiElement"; (L46), field_declaration "Group"; (L49), field_declaration "GroupElement"; (L50), field_declaration "grouped"; (L53), field_declaration "conditionFieldName"; (L56), field_declaration "conditionFieldValue"; (L58), field_declaration "aggregate"; (L60)
- **imports (25):** com.amadeus.farexpert.gui.general.container.FQPanel, com.amadeus.farexpert.gui.validity.IValueChangedListener, com.amadeus.farexpert.gui.validity.IValueChangedProducer, com.amadeus.farexpert.txn.wfx.gui.component.EnumerationFieldComponent, com.amadeus.farexpert.txn.wfx.gui.component.FQAutoGui, com.amadeus.farexpert.txn.wfx.gui.component.FXGuiFactory, com.amadeus.farexpert.txn.wfx.gui.component.GenericComponent, com.amadeus.farexpert.txn.wfx.gui.component.GroupComponent, com.amadeus.farexpert.txn.wfx.gui.component.GroupElement, com.amadeus.farexpert.txn.wfx.gui.component.OwnerFieldComponent, com.amadeus.farexpert.txn.wfx.xmleditor.XercesUtilities, java.awt.GridBagLayout, java.util.ArrayList, java.util.HashMap, java.util.HashSet, java.util.Iterator, java.util.List, java.util.Map, java.util.Set, java.util.SortedSet, java.util.TreeSet, java.util.Vector, org.w3c.dom.Document, org.w3c.dom.Element, org.w3c.dom.NodeList
- **calls (66):** FXGuiFactory, XercesUtilities, aConfigDocument, aContainer, aRoot, add, addComboxBoxValueChangedListener, allGui, childNode, children, comp, criteria, criterias, defaultStatus, element, elements, equals, getFirstChild, getLength, getNodeValue, group, groupElt, groups, groupsDataForInitRefresh, guiElements, init, initGroupElement, isEmpty, item, listener, loadRootSetup, loadXmlConfig, myComponent, myCriterias, myDisplayNodes, myDocument, myExplorerCriterias, myExplorerDisplayNodes, myGroupComponent, myGroupElementComponent, myMKeyNodes, myModifiableProviderNodes, mySpecificVersionStatus, newGuiItem, nodeName, nodeNames, parent, parentElement, permittedChildren, root, tempArrayList, theComponents, theCurrentComponent, theCurrentGroupComponent, theDisplayContentList, theGuiElement, theHistoryItemElement, theIt, theNewValue, theNode, thePanel, thePathElement, theTextItem, theTextItemList, theTextNodes, xpaths

## JFXWfv\src_dev\test\TestWfv.java (java, 3271 bytes)
- **defs:** class TestWfv (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "DEVFQT"; (L15), field_declaration "QUAL"; (L17), field_declaration "FR"; (L18), field_declaration "TNCE1A01AD"; (L19)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWgm\src\main\java\com\amadeus\farexpert\txn\wgm\WgmTransaction.java (java, 13085 bytes)
- **defs:** class AbstractStdTransaction (L52), field_declaration Module"; (L60), field_declaration "wgm"; (L63), field_declaration "com/amadeus/farexpert/txn/wgm/resources/"; (L66), field_declaration "com/amadeus/farexpert/resources/"; (L70), field_declaration myWelcomePage; (L73), field_declaration myTxnInstance; (L83), field_declaration IErrorDataEntityAdapter.NewTypeErrorDEAdapter (L88)
- **imports (20):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.globalupdate.facade.GlobalUpdateKeys, com.amadeus.farexpert.txn.wgm.facade.WgmFacade, com.amadeus.farexpert.txn.wgm.gui.container.WgmDisplayContainer, com.amadeus.farexpert.txn.wgm.gui.container.WgmUpdateContainerCreation, com.amadeus.farexpert.txn.wgm.gui.container.WgmUpdateContainerDiscontinuation, com.amadeus.farexpert.txn.wgm.gui.container.WgmUpdateContainerModification, com.amadeus.farexpert.txn.wgm.gui.container.WgmUpdateContainerValidation, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.UIManager
- **calls (13):** BundleManager, Log, UIManager, WgmTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, launchNewFlow, myTxnInstance, registerTxn, theWorkflow

## JFXWfx\src\main\java\com\amadeus\farexpert\txn\wfx\WfxTransaction.java (java, 21492 bytes)
- **defs:** class WfxDataKeys (L70), field_declaration myOptionsPanel; (L72), field_declaration myFromDbFlowButton; (L74), field_declaration myFromFileFlowButton; (L76), field_declaration myServletURL; (L78), field_declaration "com/amadeus/farexpert/txn/wfx/resources/"; (L80), field_declaration BUNDLE_PATH; (L82), field_declaration "com/amadeus/farexpert/txn/wfx/help/"; (L84)
- **imports (46):** com.amadeus.farexpert.fwk.api.Application, com.amadeus.farexpert.fwk.api.ITransaction, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.IWelcomePage, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.facade.IFacade, com.amadeus.farexpert.fwk.api.window.IWindowContent, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.role.DefaultEncodings, com.amadeus.farexpert.gui.role.IGeoEncodingSource, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.gui.util.ConnectionPopUp2, com.amadeus.farexpert.gui.util.ICallback, com.amadeus.farexpert.txn.wfx.businessdata.XmlRequest, com.amadeus.farexpert.txn.wfx.conversation.WfxConversationManager, com.amadeus.farexpert.txn.wfx.facade.WfxDataKeys, com.amadeus.farexpert.txn.wfx.facade.WfxEditionFacade, com.amadeus.farexpert.txn.wfx.facade.WfxSelectionFacade, com.amadeus.farexpert.txn.wfx.xmleditor.MKeyManager, com.amadeus.farexpert.txn.wfx.xmleditor.routingxtreme.Preferences, com.amadeus.farexpert.txn.wfx.xmleditor.schema.MalformedSchemaException, com.amadeus.farexpert.txn.wfx.xmleditor.schema.SchemaParser, com.amadeus.farexpert.txn.wfx.xmleditor.schema.TypeStorage, java.awt.BorderLayout, java.awt.FlowLayout, java.awt.Font, java.awt.GridBagConstraints, java.awt.GridBagLayout, java.awt.Insets, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.lang.reflect.Constructor, java.net.URL, java.text.SimpleDateFormat, java.util.Date, java.util.List, javax.swing.Box, javax.swing.Icon, javax.swing.JButton, javax.swing.JDialog, javax.swing.JFrame, javax.swing.JLabel, javax.swing.JPanel, javax.swing.SwingConstants, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (69):** Application, Box, BundleManager, Class, DefaultEncodings, JDialog, JFrame, Log, MKeyManager, Preferences, SwingUtilities, TypeStorage, UIManager, WaitingPopUp, WfxConversationManager, WfxTransaction, add, addComponentHelp, addFlow, displayPopUp, e, enableOnAvailability, getClassLoader, getDebugInfo, getFrame, getGeoAirportEncoding, getGeoDefaultEncoding, getIFlowManager, getIHelpManager, getIInstanceLimiter, getName, getResource, getSchemaURL, getServletURL, getTxnCode, getTxnInstance, initializeTransaction, initializeWfxTransaction, isActive, launchFromDBFlow, launchFromFileFlow, launchHelp, myDateFormatter, myFromDbFlowButton, myFromFileFlowButton, myOptionsPanel, mySubTransactionName, myTxnInstance, ourGuiConfig, println, setContentPane, setLayout, setSize, setWelcomePage, setisMKeyFilteringSystemActive, theClassToLoad, theConfig, theConst, theContentPane, theFooter, theGui, theHeader, theLabel, theParser, thePopup, theWorkflow, toUpperCase, url

## JFXWgm\src_dev\test\TestWgm.java (java, 2736 bytes)
- **defs:** class TestWgm (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWgm\src\test\java\TestWgm.java (java, 2741 bytes)
- **defs:** class TestWgm (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWgn\src\main\java\com\amadeus\farexpert\txn\wgn\WgnTransaction.java (java, 13460 bytes)
- **defs:** class AbstractStdTransaction (L51), field_declaration "wgn..maintransactiontitle"; (L59), field_declaration "wgn"; (L62), field_declaration "com/amadeus/farexpert/txn/wgn/resources/"; (L65), field_declaration "com/amadeus/farexpert/resources/"; (L69), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L73), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L76), field_declaration myWelcomePage; (L82)
- **imports (19):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.globalupdate.facade.GlobalUpdateKeys, com.amadeus.farexpert.product.globalupdate.gui.container.GlobalDisplayContainer, com.amadeus.farexpert.product.globalupdate.gui.container.GlobalUpdateContainerCreation, com.amadeus.farexpert.product.globalupdate.gui.container.GlobalUpdateContainerDiscontinuation, com.amadeus.farexpert.product.globalupdate.gui.container.GlobalUpdateContainerModification, com.amadeus.farexpert.product.globalupdate.gui.container.GlobalUpdateContainerValidation, com.amadeus.farexpert.txn.wgn.facade.WgnFacade, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.UIManager
- **calls (13):** BundleManager, Log, UIManager, WgnTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, launchNewFlow, myTxnInstance, registerTxn, theWorkflow

## JFXWgn\src\test\java\TestWgn.java (java, 2741 bytes)
- **defs:** class TestWgn (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWl6\src\main\java\com\amadeus\farexpert\txn\wl6\Wl6Transaction.java (java, 9566 bytes)
- **defs:** class AbstractStdTransaction (L49), field_declaration module"; (L55), field_declaration "com/amadeus/farexpert/txn/wl6/resources/"; (L58), field_declaration "com/amadeus/farexpert/product/bookingservices/workflow/resources/bookingservices.xml"; (L64), field_declaration ourTxnInstance; (L74), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L77), constructor_declaration Wl6Transaction (L95), method @Override (L100)
- **imports (22):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.bookingservices.facade.BookingKeys, com.amadeus.farexpert.txn.wl6.facade.Wl6Facade, com.amadeus.farexpert.txn.wl6.facade.Wl6Keys, com.amadeus.farexpert.txn.wl6.gui.container.Wl6CreateFromContainer, com.amadeus.farexpert.txn.wl6.gui.container.Wl6DisplayContainer, com.amadeus.farexpert.txn.wl6.gui.container.Wl6SelectionContainer, com.amadeus.farexpert.txn.wl6.gui.container.Wl6UpdateContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JPanel, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (19):** BundleManager, Log, SwingUtilities, UIManager, Wl6Transaction, aTxn, addComponentHelp, addFlow, getClass, getIFlowManager, getName, getOptionsPanel, launchNewFlow, myStartFlowButton, ourTxnInstance, registerTxn, setSize, theWorkflow, txn

## JFXWgn\src_dev\test\TestWgn.java (java, 2736 bytes)
- **defs:** class TestWgn (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWl6\src_dev\test\TestWl6.java (java, 2736 bytes)
- **defs:** class TestWl6 (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWl6\src\test\java\TestWl6.java (java, 2741 bytes)
- **defs:** class TestWl6 (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWla\src\test\java\LaunchWla.java (java, 2743 bytes)
- **defs:** class LaunchWla (L10), field_declaration "FUNC"; (L12), field_declaration "FT"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWla\src\main\java\com\amadeus\farexpert\txn\wla\WlaTransaction.java (java, 7247 bytes)
- **defs:** class IFlowLauncher (L33), field_declaration "com/amadeus/farexpert/txn/wla/resources/"; (L38), field_declaration "com/amadeus/farexpert/txn/wla/workflow/resources/"; (L43), field_declaration "ManageLocationAggregate.xml"; (L44), field_declaration "wla"; (L47), field_declaration "com/amadeus/farexpert/help/wla/locationaggregates_v1.0-generic-en.hs"; (L50), field_declaration "com/amadeus/farexpert/help/wla/HelpTable.xml"; (L53), constructor_declaration WlaTransaction (L60)
- **imports (17):** com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.txn.wla.facade.WlaFacade, com.amadeus.farexpert.txn.wla.facade.WlaKeys, java.awt.BorderLayout, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.Box, javax.swing.SwingConstants, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (27):** Box, BundleManager, LocaggProduct, Log, SwingUtilities, UIManager, WlaTransaction, aTxn, add, addActionListener, addComponentHelp, addFlow, ex, getClassLoader, getFrame, getIFlowManager, getIHelpManager, getName, getTxnInstance, launchNewFlow, myLabel1, myTxnInstance, println, removeAll, setLayout, setSize, theWorkflow

## JFXWla\src_dev\test\LaunchWla.java (java, 2738 bytes)
- **defs:** class LaunchWla (L11), field_declaration "FUNC"; (L13), field_declaration "FT"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWlc\src\main\java\com\amadeus\farexpert\txn\wlc\WlcTransaction.java (java, 7885 bytes)
- **defs:** class ATCServicesKeys (L49), field_declaration module"; (L56), field_declaration "com/amadeus/farexpert/product/atcservices/workflow/resources/Workflow.xml"; (L58), field_declaration ourTxnInstance; (L65), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L66), constructor_declaration WlcTransaction (L71), method getErrorDataEntityAdapter (L75), method launchNewFlow (L83)
- **imports (20):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.atcservices.facade.ATCServicesKeys, com.amadeus.farexpert.txn.wlc.facade.WlcFacade, com.amadeus.farexpert.txn.wlc.facade.WlcKeys, com.amadeus.farexpert.txn.wlc.gui.container.WlcCreateFromContainer, com.amadeus.farexpert.txn.wlc.gui.container.WlcPrimaryContainer, com.amadeus.farexpert.txn.wlc.gui.container.WlcSelectionContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (15):** BundleManager, Log, SwingUtilities, UIManager, WlcTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, initNonGraphical, launchNewFlow, ourTxnInstance, setSize, theWorkflow

## JFXWlc\src\test\java\TestWlc.java (java, 2741 bytes)
- **defs:** class TestWlc (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWlc\src_dev\test\TestWlc.java (java, 2736 bytes)
- **defs:** class TestWlc (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWlr\src\main\java\com\amadeus\farexpert\txn\wlr\WlrTransaction.java (java, 8411 bytes)
- **defs:** class WlrKeys (L54), field_declaration Module"; (L62), field_declaration "wlr"; (L65), field_declaration "com/amadeus/farexpert/product/rulecondservices/workflow/resources/"; (L69), field_declaration myTxnInstance; (L78), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L80), constructor_declaration WlrTransaction (L85), method @Override (L92)
- **imports (23):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.product.rulecondservices.facade.RuleCondServicesKeys, com.amadeus.farexpert.product.ruleservices.facade.RuleKeys, com.amadeus.farexpert.txn.wlr.facade.WlrFacade, com.amadeus.farexpert.txn.wlr.facade.WlrKeys, com.amadeus.farexpert.txn.wlr.gui.container.WlrCreateFromContainer, com.amadeus.farexpert.txn.wlr.gui.container.WlrPrimaryContainer, com.amadeus.farexpert.txn.wlr.gui.container.WlrSelectionContainer, java.awt.EventQueue, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JPanel, javax.swing.UIManager
- **calls (17):** BundleManager, EventQueue, LocaggProduct, Log, UIManager, WlrTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, getOptionsPanel, initNonGraphical, launchNewFlow, myTxnInstance, setSize, theWorkflow

## JFXWlr\src\test\java\TestWlr.java (java, 2741 bytes)
- **defs:** class TestWlr (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWlr\src_dev\test\TestWlr.java (java, 2736 bytes)
- **defs:** class TestWlr (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWlx\src\main\java\com\amadeus\farexpert\txn\wlx\WlxTransaction.java (java, 9080 bytes)
- **defs:** class AbstractStdTransaction (L47), field_declaration Module"; (L54), field_declaration "wlx"; (L57), field_declaration "com/amadeus/farexpert/txn/wlx/resources/"; (L60), field_declaration myTxnInstance; (L74), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L77), constructor_declaration WlxTransaction (L86), method getErrorDataEntityAdapter (L99)
- **imports (20):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.ruledefservices.facade.RuleDefKeys, com.amadeus.farexpert.txn.wlx.facade.WlxFacade, com.amadeus.farexpert.txn.wlx.gui.container.WlxDisplayContainer, com.amadeus.farexpert.txn.wlx.gui.container.WlxSelDefaultContainer, com.amadeus.farexpert.txn.wlx.gui.container.WlxSelFromContainer, com.amadeus.farexpert.txn.wlx.gui.container.WlxUpdateContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JPanel, javax.swing.UIManager
- **calls (14):** BundleManager, Log, UIManager, WlxTransaction, aTxn, addComponentHelp, addFlow, getIFlowManager, getOptionsPanel, launchNewFlow, myStartFlowButton, myTxnInstance, registerTxn, theWorkflow

## JFXWlx\src\test\java\TestWlx.java (java, 2741 bytes)
- **defs:** class TestWlx (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWlx\src_dev\test\TestWlx.java (java, 2736 bytes)
- **defs:** class TestWlx (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWly\src\main\resources\java\TestWly.java (java, 2719 bytes)
- **defs:** class TestWly (L9), field_declaration "FUNC"; (L11), field_declaration "FR"; (L12), field_declaration "TNCE1A01AD"; (L13), field_declaration "1A"; (L14), field_declaration "DEVFQT"; (L15), field_declaration "QUAL"; (L17), field_declaration "FR"; (L18)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWly\src\main\java\com\amadeus\farexpert\txn\wly\WlyTransaction.java (java, 10897 bytes)
- **defs:** class AbstractStdTransaction (L48), field_declaration Module"; (L55), field_declaration "wly"; (L58), field_declaration "com/amadeus/farexpert/txn/wly/resources/"; (L61), field_declaration "discontinue.gif"; (L65), field_declaration "contentview.gif"; (L68), field_declaration "discontinue_date.gif"; (L71), field_declaration "dummySpacer.gif"; (L74)
- **imports (22):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.routingservices.facade.RoutingKeys, com.amadeus.farexpert.txn.wly.facade.WlyFacade, com.amadeus.farexpert.txn.wly.gui.container.WlyCreateContainer, com.amadeus.farexpert.txn.wly.gui.container.WlyCreateFromContainer, com.amadeus.farexpert.txn.wly.gui.container.WlyDisplayContainer, com.amadeus.farexpert.txn.wly.gui.container.WlyDisplaySecondaryContainer, com.amadeus.farexpert.txn.wly.gui.container.WlySelectionContainer, com.amadeus.farexpert.txn.wly.gui.container.WlyUpdateContainer, com.amadeus.farexpert.txn.wly.gui.container.WlyUpdateSecondaryContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.UIManager
- **calls (13):** BundleManager, Log, UIManager, WlyTransaction, aTxn, addComponentHelp, addFlow, getIFlowManager, launchNewFlow, myStartFlowButton, myTxnInstance, registerTxn, theWorkflow

## JFXWly\src\test\java\TestWly.java (java, 2741 bytes)
- **defs:** class TestWly (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWly\src_dev\test\TestWly.java (java, 2736 bytes)
- **defs:** class TestWly (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWmc\src\test\java\TestWmc.java (java, 5533 bytes)
- **defs:** class TestWmc (L15), field_declaration "FUNC"; (L16), field_declaration "FY"; (L17), field_declaration "TNCE1A01AD"; (L18), field_declaration "DEVFQT"; (L19), field_declaration "QUAL"; (L20), field_declaration "FY"; (L21), field_declaration "TNCE1A01AD"; (L22)
- **imports (5):** com.amadeus.farexpert.fwk.api.model.OfficeID, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, test.TestAPI, validation.testtool.PBResponseAutomat.PBResponseAutomat, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (10):** OfficeID, ResponseAutomat, TestAPI, equals, equalsIgnoreCase, loadConfiguration, setTestFilePath, theLogin, thePwd, theTestAPI

## JFXWmc\src\main\java\com\amadeus\farexpert\txn\wmc\WmcTransaction.java (java, 8474 bytes)
- **defs:** class WmcKeys (L47), field_declaration Rules"; (L54), field_declaration "com/amadeus/farexpert/help/milesandcash/"; (L56), field_declaration "com/amadeus/farexpert/help/milesandcash/helpTable.xml"; (L57), field_declaration "com/amadeus/farexpert/txn/wmc/workflow/resources/Workflow.xml"; (L58), field_declaration ourTxnInstance; (L65), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L66), constructor_declaration WmcTransaction (L71)
- **imports (18):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.Application, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.txn.wmc.facade.WmcFacade, com.amadeus.farexpert.txn.wmc.facade.WmcKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (21):** Application, BundleManager, LocaggProduct, Log, SwingUtilities, UIManager, WmcTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, getISessionInfo, getOfficeId, getSecondaryOfficeId, initNonGraphical, launchNewFlow, ourTxnInstance, setSize, theOfficeId, theWorkflow

## JFXWmc\src_dev\test\TestWmc.java (java, 5528 bytes)
- **defs:** class TestWmc (L16), field_declaration "FUNC"; (L17), field_declaration "FY"; (L18), field_declaration "TNCE1A01AD"; (L19), field_declaration "DEVFQT"; (L20), field_declaration "QUAL"; (L21), field_declaration "FY"; (L22), field_declaration "TNCE1A01AD"; (L23)
- **imports (4):** com.amadeus.farexpert.fwk.api.model.OfficeID, com.amadeus.farexpert.fwk.api.pbuffer.IPBCommunicationInterface, validation.testtool.PBResponseAutomat.PBResponseAutomat, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (10):** OfficeID, ResponseAutomat, TestAPI, equals, equalsIgnoreCase, loadConfiguration, setTestFilePath, theLogin, thePwd, theTestAPI

## JFXWmk\src\main\java\com\amadeus\farexpert\txn\wmk\WmkTransaction.java (java, 8639 bytes)
- **defs:** class IFlowLauncher (L52), field_declaration Aggregate"; (L59), field_declaration "com/amadeus/farexpert/help/market/HelpTable.xml"; (L61), field_declaration "com/amadeus/farexpert/help/market/amadeusmarketaggregate-onlinehelp_v1.0-generic-en.hs"; (L62), field_declaration "Workflow.xml"; (L63), field_declaration myTxnInstance; (L70), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L71), constructor_declaration WmkTransaction (L75)
- **imports (20):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.marketagg.api.MarketAggProduct, com.amadeus.farexpert.product.marketagg.facade.MarketAggKeys, com.amadeus.farexpert.product.marketagg.gui.container.MarketAggPrimaryContainer, com.amadeus.farexpert.product.marketagg.gui.container.MarketAggSelectionContainer, com.amadeus.farexpert.txn.wmk.facade.WmkFacade, com.amadeus.farexpert.txn.wmk.facade.WmkKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.UIManager
- **calls (17):** BundleManager, Log, MarketAggProduct, UIManager, WmkTransaction, aTxn, addActionListener, addComponentHelp, addFlow, ex, getClass, getIFlowManager, getName, initNonGraphical, launchNewFlow, myTxnInstance, theWorkflow

## JFXWmk\src_dev\test\TestWmk.java (java, 2432 bytes)
- **defs:** class TestWmk (L11), field_declaration "FUNC"; (L15), field_declaration "FX"; (L16), field_declaration "1A"; (L17), field_declaration "TFXP1AD5"; (L18), field_declaration "DEVFQT"; (L19), field_declaration "QUAL"; (L21), field_declaration "FY"; (L22)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWmk\src\test\java\TestWmk.java (java, 2437 bytes)
- **defs:** class TestWmk (L10), field_declaration "FUNC"; (L14), field_declaration "FX"; (L15), field_declaration "1A"; (L16), field_declaration "TFXP1AD5"; (L17), field_declaration "DEVFQT"; (L18), field_declaration "QUAL"; (L20), field_declaration "FY"; (L21)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWms\src\main\java\com\amadeus\farexpert\txn\wms\WmsTransaction.java (java, 3390 bytes)
- **defs:** class IWmsKeys (L35), field_declaration myTxnInstance; (L37), constructor_declaration WmsTransaction (L41), method initNonGraphical (L53), method initializeTransaction (L60), method launchNewFlow (L78), method getTxnInstance (L103), method setTxnInstance (L107)
- **imports (10):** com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.amuservices.AbstractAmuTransaction, com.amadeus.farexpert.product.vendoragg.api.VendoraggProduct, com.amadeus.farexpert.txn.wms.facade.IWmsKeys, com.amadeus.farexpert.txn.wms.facade.WmsFacade, com.amadeus.farexpert.txn.wms.gui.container.WmsPrimaryContainer
- **calls (12):** BundleManager, Log, VendoraggProduct, WmsTransaction, aTxn, addComponentHelp, addFlow, getIFlowManager, initNonGraphical, initializeTransaction, myTxnInstance, theWorkflow

## JFXWms\src\test\java\TestWms.java (java, 3439 bytes)
- **defs:** class TestWms (L9), field_declaration "FUNC"; (L11), field_declaration "FR"; (L12), field_declaration "TFXPDDF2"; (L13), field_declaration "DEVFQTDDF"; (L14), field_declaration "QUAL"; (L16), field_declaration "FY"; (L17), field_declaration "TFXPDDF4"; (L18)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, theOrg, thePwd, theTestAPI

## JFXWms\src_dev\test\TestWms.java (java, 3434 bytes)
- **defs:** class TestWms (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TFXPDDF2"; (L14), field_declaration "DEVFQTDDF"; (L15), field_declaration "QUAL"; (L17), field_declaration "FY"; (L18), field_declaration "TFXPDDF4"; (L19)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, theOrg, thePwd, theTestAPI

## JFXWmu\src\main\java\com\amadeus\farexpert\txn\wmu\WmuTransaction.java (java, 3400 bytes)
- **defs:** class IWmuKeys (L35), field_declaration myTxnInstance; (L38), constructor_declaration WmuTransaction (L42), method launchNewFlow (L50), method initNonGraphical (L81), method initializeTransaction (L88), method getTxnInstance (L102), method setTxnInstance (L106)
- **imports (10):** com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.amuservices.AbstractAmuTransaction, com.amadeus.farexpert.product.amuservices.gui.container.AmuPrimaryContainer, com.amadeus.farexpert.product.vendoragg.api.VendoraggProduct, com.amadeus.farexpert.txn.wmu.facade.IWmuKeys, com.amadeus.farexpert.txn.wmu.facade.WmuFacade
- **calls (12):** BundleManager, Log, VendoraggProduct, WmuTransaction, aTxn, addComponentHelp, addFlow, getIFlowManager, initNonGraphical, initializeTransaction, myTxnInstance, theWorkflow

## JFXWmu\src\test\java\TestWmu.java (java, 3997 bytes)
- **defs:** class TestWmu (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FY"; (L19), field_declaration "TFXPDDF4"; (L20)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWna\src\test\java\TestWna.java (java, 3280 bytes)
- **defs:** class TestWna (L9), field_declaration "FUNC"; (L11), field_declaration "FR"; (L12), field_declaration "TNCE1A01AD"; (L13), field_declaration "DEVFQT"; (L14), field_declaration "QUAL"; (L16), field_declaration "FR"; (L17), field_declaration "TNCE1A01AD"; (L18)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWna\src\main\java\com\amadeus\farexpert\txn\wna\WnaTransaction.java (java, 7717 bytes)
- **defs:** class AbstractStdTransaction (L45), field_declaration "com/amadeus/farexpert/product/addonservices/workflow/resources/addonservices.xml"; (L52), field_declaration myTxnInstance; (L61), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L62), constructor_declaration WnaTransaction (L66), method getErrorDataEntityAdapter (L71), method launchNewFlow (L79), method initNonGraphical (L107)
- **imports (16):** com.amadeus.farexpert.IValKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.addonservices.facade.AddonKeys, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.txn.wna.facade.WnaFacade, com.amadeus.farexpert.txn.wna.facade.WnaKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.UIManager
- **calls (12):** BundleManager, LocaggProduct, Log, UIManager, aTxn, addActionListener, addComponentHelp, addFlow, initNonGraphical, launchNewFlow, myTxnInstance, theWorkflow

## JFXWmu\src_dev\test\TestWmu.java (java, 3992 bytes)
- **defs:** class TestWmu (L12), field_declaration "FUNC"; (L14), field_declaration "FR"; (L15), field_declaration "TNCE1A01AD"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FY"; (L20), field_declaration "TFXPDDF4"; (L21)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWna\src_dev\test\TestWna.java (java, 3275 bytes)
- **defs:** class TestWna (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "DEVFQT"; (L15), field_declaration "QUAL"; (L17), field_declaration "FR"; (L18), field_declaration "TNCE1A01AD"; (L19)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWnr\src\main\java\com\amadeus\farexpert\txn\wnr\WnrTransaction.java (java, 9389 bytes)
- **defs:** class IFlowLauncher (L54), field_declaration "wnr"; (L65), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L67), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L68), field_declaration "com/amadeus/farexpert/fwk/laf/images/icons/"; (L70), field_declaration "com/amadeus/farexpert/product/rulecondservices/workflow/resources/"; (L72), field_declaration myTxnInstance; (L80), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L82)
- **imports (23):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.product.rulecondservices.facade.RuleCondServicesKeys, com.amadeus.farexpert.product.ruleservices.facade.RuleKeys, com.amadeus.farexpert.txn.wnr.facade.WnrFacade, com.amadeus.farexpert.txn.wnr.facade.WnrKeys, com.amadeus.farexpert.txn.wnr.gui.container.WnrCreateFromContainer, com.amadeus.farexpert.txn.wnr.gui.container.WnrPrimaryContainer, com.amadeus.farexpert.txn.wnr.gui.container.WnrSelectionContainer, java.awt.EventQueue, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JPanel, javax.swing.UIManager
- **calls (20):** BundleManager, EventQueue, LocaggProduct, Log, UIManager, WnrTransaction, aTxn, addActionListener, addComponentHelp, addFlow, ex, getClass, getIFlowManager, getName, getOptionsPanel, initNonGraphical, launchNewFlow, myTxnInstance, setSize, theWorkflow

## JFXWnr\src_dev\test\TestWnr.java (java, 3969 bytes)
- **defs:** class TestWnr (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FU"; (L20), field_declaration "QUAL"; (L22)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWnr\src\test\java\TestWnr.java (java, 3882 bytes)
- **defs:** class TestWnr (L10), field_declaration "USER"; (L12), field_declaration "PWD"; (L13), field_declaration "1A0FRNCERWT"; (L14), field_declaration "1A0FRNCEDDF"; (L15), field_declaration "FUNC"; (L17), field_declaration "FU"; (L18), field_declaration "QUAL"; (L20)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWnx\src_dev\test\TestWnx.java (java, 3363 bytes)
- **defs:** class TestWnx (L11), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWnx\src\test\java\TestWnx.java (java, 3368 bytes)
- **defs:** class TestWnx (L10), field_declaration "FUNC"; (L11), field_declaration "FR"; (L12), field_declaration "TNCE1A01AD"; (L13), field_declaration "1A"; (L14), field_declaration "DEVFQT"; (L15), field_declaration "QUAL"; (L17), field_declaration "FR"; (L18)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWnx\src\test\java\TestWnxWebLauncher.java (java, 1762 bytes)
- **defs:** class TestWnxWebLauncher (L11), field_declaration "JFAUCHER"; (L14), field_declaration ""; (L15), field_declaration OfficeID (L17), field_declaration OfficeID (L19), field_declaration "FUNC"; (L23), field_declaration "FT"; (L24), field_declaration "en"; (L27)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** OfficeID, ResponseAutomat, TestAPI, equals, theTestAPI

## JFXWnx\src\main\java\com\amadeus\farexpert\txn\wnx\WnxTransaction.java (java, 10570 bytes)
- **defs:** class AbstractStdTransaction (L73), field_declaration "wnx"; (L83), field_declaration "com/amadeus/farexpert/txn/wnx/resources/"; (L86), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L93), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L96), field_declaration "com/amadeus/farexpert/help/nego"; (L99), field_declaration myTxnInstance; (L111), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L114)
- **imports (21):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.ruledefservices.facade.RuleDefKeys, com.amadeus.farexpert.product.ruledefservices.gui.container.RuleDefDisplayContainer, com.amadeus.farexpert.product.ruledefservices.gui.container.RuleDefSelDefaultContainer, com.amadeus.farexpert.product.ruledefservices.gui.container.RuleDefSelFromContainer, com.amadeus.farexpert.product.ruledefservices.gui.container.RuleDefUpdateContainer, com.amadeus.farexpert.txn.wnx.facade.WnxFacade, com.amadeus.farexpert.txn.wnx.facade.WnxKeys, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JPanel, javax.swing.UIManager
- **calls (14):** BundleManager, Log, UIManager, WnxTransaction, aTxn, addComponentHelp, addFlow, getIFlowManager, getOptionsPanel, launchNewFlow, myStartFlowButton, myTxnInstance, registerTxn, theWorkflow

## JFXWnx\src_dev\test\TestWnxWebLauncher.java (java, 1610 bytes)
- **defs:** class TestWnxWebLauncher (L12), field_declaration "JFAUCHER"; (L15), field_declaration ""; (L16), field_declaration OfficeID (L18), field_declaration OfficeID (L20), field_declaration "FUNC"; (L24), field_declaration "FT"; (L25), field_declaration "en"; (L28)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** OfficeID, ResponseAutomat, TestAPI, equals, theTestAPI

## JFXWny\src\main\java\com\amadeus\farexpert\txn\wny\WnyTransaction.java (java, 10780 bytes)
- **defs:** class AbstractStdTransaction (L44), field_declaration "wny.welcome.maintransactiontitle"; (L51), field_declaration "wny"; (L54), field_declaration "com/amadeus/farexpert/txn/wny/resources/"; (L57), field_declaration "discontinue.gif"; (L61), field_declaration "contentview.gif"; (L64), field_declaration "discontinue_date.gif"; (L67), field_declaration "dummySpacer.gif"; (L70)
- **imports (16):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.routingservices.facade.RoutingKeys, com.amadeus.farexpert.product.routingservices.gui.container.RoutingCreateFromContainer, com.amadeus.farexpert.product.routingservices.gui.container.RoutingSelectionContainer, com.amadeus.farexpert.txn.wny.facade.WnyFacade, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.UIManager
- **calls (13):** BundleManager, Log, UIManager, WnyTransaction, aTxn, addComponentHelp, addFlow, getIFlowManager, launchNewFlow, myStartFlowButton, myTxnInstance, registerTxn, theWorkflow

## JFXWny\src\test\java\TestWny.java (java, 4065 bytes)
- **defs:** class TestWny (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FR"; (L20), field_declaration "QUAL"; (L22)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWny\src_dev\test\TestWny.java (java, 4060 bytes)
- **defs:** class TestWny (L13), field_declaration "USER"; (L15), field_declaration "PWD"; (L16), field_declaration "1A0FRNCERWT"; (L17), field_declaration "1A0FRNCEDDF"; (L18), field_declaration "FUNC"; (L20), field_declaration "FR"; (L21), field_declaration "QUAL"; (L23)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWpc\src\main\java\com\amadeus\farexpert\txn\wpc\WpcTransaction.java (java, 9988 bytes)
- **defs:** class IFlowLauncher (L47), field_declaration "com/amadeus/farexpert/help/ddf/"; (L54), field_declaration "com/amadeus/farexpert/help/ddf/HelpTable.xml"; (L56), field_declaration "com/amadeus/farexpert/txn/wpc/workflow/resources/"; (L57), field_declaration "com/amadeus/farexpert/product/atcservices/workflow/resources/"; (L58), field_declaration ourTxnInstance; (L65), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L66), constructor_declaration WpcTransaction (L71)
- **imports (19):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.txn.wpc.facade.WpcFacade, com.amadeus.farexpert.txn.wpc.facade.WpcKeys, com.amadeus.farexpert.txn.wpc.gui.container.WpcCreateFromContainer, com.amadeus.farexpert.txn.wpc.gui.container.WpcPrimaryContainer, com.amadeus.farexpert.txn.wpc.gui.container.WpcSelectionContainer, java.io.Serializable, javax.swing.JFrame, javax.swing.SwingUtilities, javax.swing.UIManager, javax.swing.WindowConstants
- **calls (20):** BundleManager, Log, SwingUtilities, UIManager, WpcTransaction, aTxn, addComponentHelp, addFlow, currentTitle, ex, f, getClass, getIFlowManager, getName, initNonGraphical, launchNewFlow, ourTxnInstance, setSize, setVisible, theWorkflow

## JFXWpc\src\test\java\TestWpc.java (java, 2741 bytes)
- **defs:** class TestWpc (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWpr\src\main\java\com\amadeus\farexpert\txn\wpr\WprTransaction.java (java, 11122 bytes)
- **defs:** class IFlowLauncher (L55), field_declaration "wpr"; (L66), field_declaration "com/amadeus/farexpert/product/rulecondservices/workflow/resources/"; (L70), field_declaration "com/amadeus/farexpert/help/ddf/farexpertddf_v1.0-generic-en.hs"; (L73), field_declaration "com/amadeus/farexpert/help/ddf/HelpTable.xml"; (L76), field_declaration myTxnInstance; (L85), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L87), constructor_declaration WprTransaction (L92)
- **imports (24):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.product.rulecondservices.facade.RuleCondServicesKeys, com.amadeus.farexpert.product.ruleservices.facade.RuleKeys, com.amadeus.farexpert.txn.wpr.facade.WprFacade, com.amadeus.farexpert.txn.wpr.facade.WprKeys, com.amadeus.farexpert.txn.wpr.gui.container.WprCreateFromContainer, com.amadeus.farexpert.txn.wpr.gui.container.WprPrimaryContainer, com.amadeus.farexpert.txn.wpr.gui.container.WprSelectionContainer, java.awt.Container, java.awt.EventQueue, java.io.Serializable, javax.swing.JFrame, javax.swing.JPanel, javax.swing.UIManager, javax.swing.WindowConstants
- **calls (22):** BundleManager, EventQueue, LocaggProduct, Log, UIManager, WprTransaction, aTxn, addComponentHelp, addFlow, currentTitle, ex, f, getClass, getIFlowManager, getName, getOptionsPanel, initNonGraphical, launchNewFlow, myTxnInstance, setSize, setVisible, theWorkflow

## JFXWpc\src_dev\test\TestWpc.java (java, 2758 bytes)
- **defs:** class TestWpc (L12), field_declaration "FUNC"; (L14), field_declaration "FR"; (L15), field_declaration "TNCE1A01AD"; (L16), field_declaration "1A"; (L17), field_declaration "DEVFQT"; (L18), field_declaration "QUAL"; (L20), field_declaration "FR"; (L21)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWpr\src_dev\test\TestWpr.java (java, 3220 bytes)
- **defs:** class TestWpr (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "DEVFQT"; (L15), field_declaration "QUAL"; (L17), field_declaration "FR"; (L18), field_declaration "TNCE1A01AD"; (L19)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWpr\src\test\java\TestWpr.java (java, 3225 bytes)
- **defs:** class TestWpr (L9), field_declaration "FUNC"; (L11), field_declaration "FR"; (L12), field_declaration "TNCE1A01AD"; (L13), field_declaration "DEVFQT"; (L14), field_declaration "QUAL"; (L16), field_declaration "FR"; (L17), field_declaration "TNCE1A01AD"; (L18)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWr6\src\main\java\com\amadeus\farexpert\txn\wr6\Wr6Transaction.java (java, 10323 bytes)
- **defs:** class AbstractStdTransaction (L52), field_declaration "wr6.welcome.maintransactiontitle"; (L59), field_declaration "com/amadeus/farexpert/txn/wr6/resources/"; (L62), field_declaration "com/amadeus/farexpert/product/bookingservices/workflow/resources/bookingservices.xml"; (L68), field_declaration "com/amadeus/farexpert/help/nego/userinformation_v1.0-generic-en.hs"; (L71), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L74), field_declaration ourTxnInstance; (L84), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L87)
- **imports (22):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.bookingservices.facade.BookingKeys, com.amadeus.farexpert.product.bookingservices.gui.container.BookingCreateFromContainer, com.amadeus.farexpert.product.bookingservices.gui.container.BookingDisplayContainer, com.amadeus.farexpert.product.bookingservices.gui.container.BookingSelectionContainer, com.amadeus.farexpert.product.bookingservices.gui.container.BookingUpdateContainer, com.amadeus.farexpert.txn.wr6.facade.Wr6Facade, com.amadeus.farexpert.txn.wr6.facade.Wr6Keys, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JPanel, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (18):** BundleManager, Log, SwingUtilities, UIManager, Wr6Transaction, addComponentHelp, addFlow, getClass, getIFlowManager, getName, getOptionsPanel, launchNewFlow, myStartFlowButton, ourTxnInstance, registerTxn, setSize, theWorkflow, txn

## JFXWr6\src\test\java\TestWr6.java (java, 4003 bytes)
- **defs:** class TestWr6 (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FU"; (L20), field_declaration "QUAL"; (L22)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWr6\src_dev\test\TestWr6.java (java, 3998 bytes)
- **defs:** class TestWr6 (L13), field_declaration "USER"; (L15), field_declaration "PWD"; (L16), field_declaration "1A0FRNCERWT"; (L17), field_declaration "1A0FRNCEDDF"; (L18), field_declaration "FUNC"; (L20), field_declaration "FU"; (L21), field_declaration "QUAL"; (L23)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWre\src\main\java\com\amadeus\farexpert\txn\wre\WreTransaction.java (java, 10089 bytes)
- **defs:** class ITransaction (L51), field_declaration "com/amadeus/farexpert/txn/wre/resources/"; (L56), field_declaration "wre"; (L60), field_declaration "com/amadeus/farexpert/help/rates/amadeusbankersrates_v1.0-generic-en.hs"; (L63), field_declaration "com/amadeus/farexpert/help/rates/HelpTable.xml"; (L66), field_declaration "com/amadeus/farexpert/txn/wre/workflow/resources/"; (L68), field_declaration "ManageRates.xml"; (L69), field_declaration myOptionsPanel; (L78)
- **imports (26):** com.amadeus.farexpert.fwk.api.ITransaction, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.IWelcomePage, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.window.IWindowContent, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.fwk.api.workflow.IWorkflowExceptionHandler, com.amadeus.farexpert.fwk.api.workflow.WorkflowException, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.txn.wre.facade.WreFacade, com.amadeus.farexpert.txn.wre.workflow.RatesRequestException, java.awt.BorderLayout, java.awt.FlowLayout, java.awt.Font, java.awt.Insets, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.text.SimpleDateFormat, javax.swing.Box, javax.swing.Icon, javax.swing.JButton, javax.swing.JLabel, javax.swing.JOptionPane, javax.swing.JPanel, javax.swing.SwingConstants, javax.swing.UIManager
- **calls (30):** Box, BundleManager, Log, UIManager, WreTransaction, aTxn, add, addComponentHelp, addFlow, getClass, getClassLoader, getDate, getIFlowManager, getName, getRefDate, getRefDateProvider, getSize, getStyle, launchHelp, launchNewFlow, myOptionsPanel, myRatesFlowButton, myTxnInstance, setLayout, theException, theFooter, theHeader, theLabel, theWorkflow

## JFXWre\src\test\java\LaunchWre.java (java, 2743 bytes)
- **defs:** class LaunchWre (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWre\src_dev\test\LaunchWre.java (java, 2738 bytes)
- **defs:** class LaunchWre (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWre\src_junit\unittests\TestErrorDataEntity.java (java, 1465 bytes)
- **defs:** class TestCase (L16), field_declaration = (L19), method test1 (L24)
- **imports (3):** com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.txn.wre.conversation.util.DataEntityAttribute, junit.framework.TestCase
- **calls (3):** assertEquals, edea, trim

## JFXWro\src\main\java\com\amadeus\farexpert\txn\wro\WroTransaction.java (java, 8376 bytes)
- **defs:** class WroKeys (L52), field_declaration "wro"; (L63), field_declaration "com/amadeus/farexpert/product/rulecondservices/workflow/resources/"; (L67), field_declaration "com/amadeus/farexpert/help/ddf/farexpertddf_v1.0-generic-en.hs"; (L70), field_declaration "com/amadeus/farexpert/help/ddf/HelpTable.xml"; (L73), field_declaration myTxnInstance; (L82), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L84), constructor_declaration WroTransaction (L89)
- **imports (21):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.rulecondservices.facade.RuleCondServicesKeys, com.amadeus.farexpert.product.ruleservices.facade.RuleKeys, com.amadeus.farexpert.txn.wro.facade.WroFacade, com.amadeus.farexpert.txn.wro.facade.WroKeys, com.amadeus.farexpert.txn.wro.gui.container.WroCreateFromContainer, com.amadeus.farexpert.txn.wro.gui.container.WroPrimaryContainer, com.amadeus.farexpert.txn.wro.gui.container.WroSelectionContainer, java.awt.EventQueue, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JPanel, javax.swing.UIManager
- **calls (16):** BundleManager, EventQueue, Log, UIManager, WroTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, getOptionsPanel, initNonGraphical, launchNewFlow, myTxnInstance, setSize, theWorkflow

## JFXWro\src\test\java\TestWro.java (java, 3225 bytes)
- **defs:** class TestWro (L9), field_declaration "FUNC"; (L11), field_declaration "FR"; (L12), field_declaration "TNCE1A01AD"; (L13), field_declaration "DEVFQT"; (L14), field_declaration "QUAL"; (L16), field_declaration "FR"; (L17), field_declaration "TNCE1A01AD"; (L18)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWro\src_dev\test\TestWro.java (java, 3220 bytes)
- **defs:** class TestWro (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "DEVFQT"; (L15), field_declaration "QUAL"; (L17), field_declaration "FR"; (L18), field_declaration "TNCE1A01AD"; (L19)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (7):** ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWs8\src\main\java\com\amadeus\farexpert\txn\ws8\Ws8Transaction.java (java, 11332 bytes)
- **defs:** class AbstractStdTransaction (L31), field_declaration module"; (L37), field_declaration "com/amadeus/farexpert/txn/ws8/workflow/resources/Workflow.xml"; (L39), field_declaration "com/amadeus/farexpert/txn/ws8/workflow/resources/ReportWorkflow.xml"; (L40), field_declaration ourTxnInstance; (L47), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L48), field_declaration myReportFlowButton; (L51), constructor_declaration Ws8Transaction (L56)
- **imports (25):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.locagg.api.LocaggProduct, com.amadeus.farexpert.product.marketagg.api.MarketAggProduct, com.amadeus.farexpert.product.vendoragg.api.VendoraggProduct, com.amadeus.farexpert.txn.ws8.facade.ReportFacade, com.amadeus.farexpert.txn.ws8.facade.Ws8Facade, com.amadeus.farexpert.txn.ws8.facade.Ws8Keys, java.awt.FlowLayout, java.awt.Insets, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.JButton, javax.swing.JFrame, javax.swing.JLabel, javax.swing.JPanel, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (32):** BundleManager, LocaggProduct, Log, MarketAggProduct, SwingUtilities, UIManager, VendoraggProduct, Ws8Transaction, aTxn, aWelcomePage, add, addActionListener, addActionToButton, addComponentHelp, addFlow, getComponent, getIFlowManager, initNonGraphical, launchNewFlow, launchReportFlow, ourTxnInstance, setBorder, setContentAreaFilled, setFocusPainted, setFocusable, setIcon, setLayout, setMargin, setOpaque, theFrame, theReportWorkflow, theWorkflow

## JFXWs8\src\test\java\TestWs8.java (java, 4454 bytes)
- **defs:** class TestWs8 (L9), field_declaration "USER"; (L11), field_declaration "PWD"; (L12), field_declaration "1A0FRNCERWT"; (L13), field_declaration "1A0FRNCEDDF"; (L14), field_declaration "FUNC"; (L16), field_declaration "FU"; (L17), field_declaration "QUAL"; (L19)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWs8\src_dev\test\TestWs8.java (java, 4341 bytes)
- **defs:** class TestWs8 (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FU"; (L20), field_declaration "QUAL"; (L22)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWs8\src\test\java\TestWs8WebLauncher.java (java, 1613 bytes)
- **defs:** class TestWs8WebLauncher (L10), field_declaration "JFAUCHER"; (L13), field_declaration ""; (L14), field_declaration OfficeID (L16), field_declaration OfficeID (L18), field_declaration "FUNC"; (L22), field_declaration "FT"; (L23), field_declaration "en"; (L26)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** OfficeID, ResponseAutomat, TestAPI, equals, theTestAPI

## JFXWtc\src\main\java\com\amadeus\farexpert\txn\wtc\WtcTransaction.java (java, 7956 bytes)
- **defs:** class ATCServicesKeys (L48), field_declaration "wtc.welcome.maintransactiontitle"; (L55), field_declaration "com/amadeus/farexpert/help/nego/"; (L57), field_declaration "com/amadeus/farexpert/help/nego/HelpTable.xml"; (L58), field_declaration "com/amadeus/farexpert/product/atcservices/workflow/resources/Workflow.xml"; (L59), field_declaration ourTxnInstance; (L66), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L67), constructor_declaration WtcTransaction (L72)
- **imports (19):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.atcservices.facade.ATCServicesKeys, com.amadeus.farexpert.product.atcservices.gui.containers.ATCCreateFromContainer, com.amadeus.farexpert.product.atcservices.gui.containers.ATCSelectionContainer, com.amadeus.farexpert.txn.wtc.facade.WtcFacade, com.amadeus.farexpert.txn.wtc.facade.WtcKeys, com.amadeus.farexpert.txn.wtc.gui.container.WtcPrimaryContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (15):** BundleManager, Log, SwingUtilities, UIManager, WtcTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, initNonGraphical, launchNewFlow, ourTxnInstance, setSize, theWorkflow

## JFXWs8\src_dev\test\TestWs8WebLauncher.java (java, 1610 bytes)
- **defs:** class TestWs8WebLauncher (L12), field_declaration "JFAUCHER"; (L15), field_declaration ""; (L16), field_declaration OfficeID (L18), field_declaration OfficeID (L20), field_declaration "FUNC"; (L24), field_declaration "FT"; (L25), field_declaration "en"; (L28)
- **imports (2):** com.amadeus.farexpert.fwk.api.model.OfficeID, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** OfficeID, ResponseAutomat, TestAPI, equals, theTestAPI

## JFXWtc\src\test\java\TestWtc.java (java, 2743 bytes)
- **defs:** class TestWtc (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWtc\src_dev\test\TestWtc.java (java, 2736 bytes)
- **defs:** class TestWtc (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWto\src\main\java\com\amadeus\farexpert\txn\wto\WtoTransaction.java (java, 7698 bytes)
- **defs:** class WtoKeys (L46), field_declaration "com/amadeus/farexpert/help/ddf/"; (L53), field_declaration "com/amadeus/farexpert/help/ddf/HelpTable.xml"; (L55), field_declaration "com/amadeus/farexpert/txn/wto/workflow/resources/Workflow.xml"; (L56), field_declaration ourTxnInstance; (L63), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L64), constructor_declaration WtoTransaction (L69), method getErrorDataEntityAdapter (L73)
- **imports (18):** com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.txn.wto.facade.WtoFacade, com.amadeus.farexpert.txn.wto.facade.WtoKeys, com.amadeus.farexpert.txn.wto.gui.container.WtoCreateFromContainer, com.amadeus.farexpert.txn.wto.gui.container.WtoPrimaryContainer, com.amadeus.farexpert.txn.wto.gui.container.WtoSelectionContainer, java.awt.event.ActionEvent, java.awt.event.ActionListener, java.io.Serializable, javax.swing.SwingUtilities, javax.swing.UIManager
- **calls (15):** BundleManager, Log, SwingUtilities, UIManager, WtoTransaction, aTxn, addActionListener, addComponentHelp, addFlow, getIFlowManager, initNonGraphical, launchNewFlow, ourTxnInstance, setSize, theWorkflow

## JFXWto\src\test\java\TestWto.java (java, 2741 bytes)
- **defs:** class TestWto (L10), field_declaration "FUNC"; (L12), field_declaration "FR"; (L13), field_declaration "TNCE1A01AD"; (L14), field_declaration "1A"; (L15), field_declaration "DEVFQT"; (L16), field_declaration "QUAL"; (L18), field_declaration "FR"; (L19)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWto\src_dev\test\TestWto.java (java, 2736 bytes)
- **defs:** class TestWto (L11), field_declaration "FUNC"; (L13), field_declaration "FR"; (L14), field_declaration "TNCE1A01AD"; (L15), field_declaration "1A"; (L16), field_declaration "DEVFQT"; (L17), field_declaration "QUAL"; (L19), field_declaration "FR"; (L20)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWva\src\main\java\com\amadeus\farexpert\txn\wva\WvaTransaction.java (java, 6688 bytes)
- **defs:** class IFlowLauncher (L35), field_declaration "com/amadeus/farexpert/txn/wva/resources/"; (L40), field_declaration "com/amadeus/farexpert/txn/wva/workflow/resources/"; (L42), field_declaration "Manage_Vendor_Aggregate.xml"; (L43), field_declaration "wva"; (L46), field_declaration "com/amadeus/farexpert/help/wva/vendor_aggregates_v2.1-generic-en.hs"; (L49), field_declaration "com/amadeus/farexpert/help/wva/HelpTable.xml"; (L52), method launchNewFlow (L54)
- **imports (18):** com.amadeus.farexpert.fwk.api.Application, com.amadeus.farexpert.fwk.api.IFlowLauncher, com.amadeus.farexpert.fwk.api.ITransaction, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.product.vendoragg.api.VendoraggProduct, com.amadeus.farexpert.txn.wva.facade.WvaFacade, com.amadeus.farexpert.txn.wva.facade.WvaKeys, java.awt.BorderLayout, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.Box, javax.swing.SwingConstants, javax.swing.UIManager
- **calls (26):** Application, Box, BundleManager, Log, UIManager, VendoraggProduct, WvaTransaction, aTxn, add, addComponentHelp, addFlow, ex, getClass, getClassLoader, getIFlowManager, getISessionInfo, getName, getOfficeId, launchNewFlow, myLabel1, myStartFlowButton, myTxnInstance, removeAll, setLayout, theOfficeId, theWorkflow

## JFXWva\src\test\java\LaunchWva.java (java, 3949 bytes)
- **defs:** class LaunchWva (L12), field_declaration "USER"; (L14), field_declaration "PWD"; (L15), field_declaration "1A0FRNCERWT"; (L16), field_declaration "1A0FRNCEDDF"; (L17), field_declaration "FUNC"; (L19), field_declaration "FU"; (L20), field_declaration "QUAL"; (L22)
- **imports (3):** com.amadeus.farexpert.fwk.api.model.OfficeID, test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (8):** OfficeID, ResponseAutomat, TestAPI, equals, theDatabase, theLogin, thePwd, theTestAPI

## JFXWvs\src\main\java\com\amadeus\farexpert\txn\wvs\WvsTransaction.java (java, 6127 bytes)
- **defs:** class implements (L41), field_declaration module"; (L48), field_declaration "com/amadeus/farexpert/help/nego/"; (L50), field_declaration "com/amadeus/farexpert/txn/" (L51), field_declaration ourTxnInstance; (L59), field_declaration IErrorDataEntityAdapter.OldTypeErrorDEAdapter (L65), constructor_declaration WvsTransaction (L71), method getErrorDataEntityAdapter (L76)
- **imports (14):** com.amadeus.farexpert.IProductKeys, com.amadeus.farexpert.data.general.IDataEntityAttribute, com.amadeus.farexpert.fwk.api.ITxnInstance, com.amadeus.farexpert.fwk.api.Log, com.amadeus.farexpert.fwk.api.dataentity.IErrorDataEntityAdapter, com.amadeus.farexpert.fwk.api.workflow.IWorkflow, com.amadeus.farexpert.gui.general.txn.AbstractStdTransaction, com.amadeus.farexpert.gui.general.txn.StdWelcomePage, com.amadeus.farexpert.gui.util.BundleManager, com.amadeus.farexpert.txn.wvs.facade.IWvsKeys, com.amadeus.farexpert.txn.wvs.facade.WvsFacade, java.awt.event.ActionEvent, java.awt.event.ActionListener, javax.swing.UIManager
- **calls (14):** BundleManager, Log, UIManager, WvsTransaction, aTxnInstance, addActionListener, addComponentHelp, addFlow, createWorkflow, getIFlowManager, getTxnInstance, initNonGraphical, launchNewFlow, theWorkflow

## JFXWvs\src_dev\test\TestWvs.java (java, 3083 bytes)
- **defs:** class TestWvs (L26), field_declaration "FUNC"; (L28), field_declaration "FR"; (L29), field_declaration "TNCE1A0DDF"; (L30), field_declaration "DEVFQTDDF"; (L31), field_declaration "QUAL"; (L33), field_declaration "FR"; (L34), field_declaration "TNCE1A01AD"; (L35)
- **imports (1):** validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI

## JFXWvs\src\test\java\TestWvs.java (java, 3086 bytes)
- **defs:** class TestWvs (L24), field_declaration "FUNC"; (L26), field_declaration "FR"; (L27), field_declaration "TNCE1A0DDF"; (L28), field_declaration "DEVFQTDDF"; (L29), field_declaration "QUAL"; (L31), field_declaration "FR"; (L32), field_declaration "TNCE1A01AD"; (L33)
- **imports (2):** test.TestAPI, validation.testtool.ResponseAutomat.ResponseAutomat
- **calls (5):** ResponseAutomat, TestAPI, equals, theDatabase, theTestAPI
