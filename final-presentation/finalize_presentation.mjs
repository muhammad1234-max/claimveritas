import path from "node:path";
import {pathToFileURL} from "node:url";
const root=path.resolve(import.meta.dirname,"..");
const skill=process.env.PRESENTATIONS_SKILL_DIR;
const python=process.env.RUNTIME_PYTHON;
if(!skill || !python) throw Error("Set PRESENTATIONS_SKILL_DIR and RUNTIME_PYTHON.");
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,"container_tools/artifact_tool_utils.mjs")).href);
const tables=[7,11,16,20,21,22];
try {
 const result=await finalizePresentation({
  workspaceDir:root,
  candidatePath:path.join(root,"tmp/final-presentation-build/candidate.pptx"),
  finalPath:path.join(root,"final-presentation/ClaimVeritas_Final_Presentation.pptx"),
  pythonExecutable:python,
  integrityValidatorPath:path.join(skill,"container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath:path.join(skill,"container_tools/inspect_presentation_layout_geometry.py"),
  explicitTotalSlideCount:23,
  requiredNativeTableOwnerSlides:tables,
  requiredNativeChartOwnerSlides:[12],
  nativeChartContracts:["12:1:count-distribution"],
  materializeLiteralChartWorkbooks:false,
  fontPolicy:{basis:"design",families:["Arial"]},
  layoutArgs:["--expected-slide-size-emu","12192000,6858000","--validate-bullet-geometry",...tables.flatMap(n=>["--require-native-table-slide",String(n)])],
  verifyArtifactToolImport:true,
  receiptPath:path.join(root,"tmp/final-presentation-build/final.validation.json")
 });
 console.log(JSON.stringify(result));
} catch(error) { console.error(error.message);process.exitCode=1; }
