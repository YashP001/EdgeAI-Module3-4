"""Build the measured Team 4 PDF; render and inspect before sharing."""
from pathlib import Path
from html import escape
import ast
import json
import re
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image
from pypdf import PdfReader
from team_motion import GESTURES,train_list,get_window

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output/pdf'; OUT.mkdir(parents=True,exist_ok=True)
T=json.loads((ROOT/'results/training.json').read_text())
H=json.loads((ROOT/'results/hardware_summary.json').read_text())
R={n:json.loads((ROOT/f'results_{n}.json').read_text()) for n in H}
NB=json.loads((ROOT/'doorbell_gesture.ipynb').read_text(encoding='utf-8'))
for name,file in [('Arial','arial.ttf'),('ArialBold','arialbd.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/file)))
pdfmetrics.registerFontFamily('Arial',normal='Arial',bold='ArialBold')
blue=colors.HexColor('#173c54'); width=499
body=ParagraphStyle('body',fontName='Arial',fontSize=9.4,leading=13.2,spaceAfter=8)
h1=ParagraphStyle('h1',parent=body,fontName='ArialBold',fontSize=20,leading=25,textColor=blue,spaceAfter=15,keepWithNext=True)
h2=ParagraphStyle('h2',parent=body,fontName='ArialBold',fontSize=12,leading=16,textColor=blue,spaceBefore=10,keepWithNext=True)
cell=ParagraphStyle('cell',parent=body,fontSize=8,leading=10.7,spaceAfter=0)
code=ParagraphStyle('code',parent=cell,fontName='Courier',fontSize=7.3,leading=10)
story=[]
def p(text,style=body):
    text=escape(str(text)); text=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',text)
    return Paragraph(text,style)
def para(text): story.append(p(text))
def title(text): story.append(p(text,h1))
def heading(text): story.append(p(text,h2))
def page(): story.append(PageBreak())
def table(rows,widths=None,codefirst=False):
    cells=[[p(v,code if codefirst and j==0 and i else cell) for j,v in enumerate(row)] for i,row in enumerate(rows)]
    t=Table(cells,colWidths=widths or [width/len(rows[0])]*len(rows[0]),repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dfeaf1')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f8fa')]),('GRID',(0,0),(-1,-1),.25,colors.HexColor('#cbd7df')),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    story.extend([t,Spacer(1,10)])
def figure(file,w=499):
    from PIL import Image as PILImage
    with PILImage.open(ROOT/file) as im: a,b=im.size
    story.extend([Image(str(ROOT/file),width=w,height=w*b/a),Spacer(1,8)])
def bench(name,place,kernel,cold=0):
    return next(x['avg_us'] for x in R[name]['bench'] if (x['place'],x['kernel'],x['cold'])==(place,kernel,cold))

title("The Doorbell That Reads Your Hand")
para('Assignments 3 and 4 combined | AI255TBD Edge AI | Team 4, EdgeX')
para('Priyanshi Gupta | Swayam Goyal | Yash Bhalotia | Yash Purwar')
para('Measured on 2 December 2026. Deadline: Sunday, 13 December 2026, 11:59 PM.')
heading('What we built')
para('A 600 -> 64 -> 32 -> 6 MLP recognises six synthetic motion gestures. We implemented symmetric quantisation in NumPy, compared PTQ and QAT at five weight precisions, and ran float, ptq8, ptq2 and qat2 models on an ESP32-S3. No converter or inference framework performs our NumPy quantisation.')
table([['Version','Plain-C correct / 120','Actual parameters, bytes','Fastest warm inference'],*[[n,f"{s['c_correct']} / 120",s['info']['model_bytes'],f"{s['best']['avg_us']:.2f} us ({s['best']['place']} + {s['best']['kernel']})"] for n,s in H.items()]],[65,115,125,194])
heading('Main result')
para('We would choose ptq8 in internal SRAM with ESP-NN SIMD: 111/120 correct (92.5%) at 763.04 us per inference. It has the same accuracy with C, ANSI and SIMD in our trials. The 2-bit models occupy the same space in this byte-per-weight implementation, while accuracy falls substantially.')
para('Plain C on the board matches each saved Python model on 120/120 predictions. Float versus 8-bit PTQ is a different comparison: they agree on 119/120 windows. We retain and explain that one rounding-sensitive difference.')
heading('Scope and review')
para('This report uses real board results, with two runs per model. Data is synthetic; these accuracy numbers do not establish real visitor performance. The team requested equal review responsibilities; the contribution section identifies those responsibilities without inventing completed individual work. Function explanations were prepared with LLM assistance and need each member\'s review. No demo video or form submission is claimed.')

page(); title('Task 1 - The sensor')
para('Team 4 has 600 training windows and 120 held-out windows, each 100 samples x 6 channels at 50 Hz. All windows are retained. Normalisation uses six training-only means and standard deviations; the same values are exported to the board. Calibration uses 300 training windows, never the held-out set.')
fig,axes=plt.subplots(4,3,figsize=(9,7.6),sharex=True)
tl=train_list(4); t=np.arange(100)/50
for j,g in enumerate(GESTURES):
    w=next(w for w,label in tl if label==g); a=get_window(4,w); row=(j//3)*2; col=j%3
    axes[row,col].plot(t,a[:,:3]/8192); axes[row,col].set_title(g)
    axes[row+1,col].plot(t,a[:,3:]/65.5)
    if col==0: axes[row,col].set_ylabel('accel (g)'); axes[row+1,col].set_ylabel('gyro (deg/s)')
    axes[row+1,col].set_xlabel('seconds')
axes[0,0].legend(['x','y','z'],fontsize=7)
fig.tight_layout(); fig.savefig(OUT/'gestures_report.png',dpi=160); plt.close(fig)
figure(Path('output/pdf/gestures_report.png'),470)
heading('Q1 - How the gestures differ')
para('Idle has small tremor around an approximately steady gravity vector. Wave has a slower repeated side-to-side pattern. Circle moves across two axes with a phase difference. Shake has faster, stronger oscillations. Knock has separated sharp impulses and decaying rebounds. Tilt changes the gravity direction smoothly and shows a sustained angular-rate event. Even idle is not zero: an accelerometer measures the support force associated with gravity, projected onto the sensor axes, with noise and bias added.')

page(); title('Tasks 2-5 - From floats to low-bit weights')
para('The float MLP has 40,742 parameters (162,968 parameter bytes). We retained the provided training schedule: Adam, 60 epochs, learning rate 0.001, dropout 0.3 and Team 4 seeds. QAT starts from this float model and fine-tunes for 15 epochs at 0.0003 for each bit width. Activations remain 8-bit; only weights change precision.')
figure(Path('ptq_vs_qat.png'),465)
table([['Weight bits','PTQ correct / 120','QAT correct / 120'],*[[b,round(T['ptq'][str(b)]*120),round(T['qat'][str(b)]*120)] for b in [8,6,4,3,2]]])
heading('Q2 - Scale and zero point')
para('A scale tells us how much real value one integer step represents: real value is approximately scale x integer. A zero point is the integer representing real zero. Our symmetric grid has zero point 0 and limits -qmax to +qmax. After ReLU, activations are nonnegative; an asymmetric mapping could use more of the int8 code range for positive values instead of leaving negative codes unused.')
heading('Q3 - Why the bias is int32')
para('Multiplying an activation integer by a weight integer gives accumulator units of in_scale x w_scale. Bias must use those same units before addition: bq = floor(b / (in_scale x w_scale) + 0.5). Hundreds of products are summed, so int8 would overflow; int32 provides the required range. We cast inputs and weights before multiplying.')

page(); title('Quantisation observations')
heading('Q4 - Where PTQ broke')
para('PTQ falls sharply at 2 bits: only 46/120 correct. Symmetric 2-bit weights use just -1, 0 and +1; many small weights disappear and others are represented coarsely. Four-bit PTQ scored 113/120, slightly above float, so the measured curve is not monotonic. We did not tune against the test set to force a smoother curve.')
heading('Q5 - Why QAT helps and how STE works')
para('QAT exposes training to rounded weights and quantised activations. It lets the optimiser adapt weights to that noisy grid. Two-bit accuracy recovered from 46 to 75 correct, but did not recover the float baseline. In x + (q - x).detach(), the forward value is q; detach removes the correction term from the gradient graph, so the derivative with respect to x is one. The backward pass therefore approximates rounding by the identity instead of its almost-everywhere zero derivative.')
heading('The 8-bit agreement check')
para('8-bit PTQ reconstructs each weight within half a scale step. It agrees with float on 119/120 answers and increases correctness from 110 to 111. Held-out index 9 is a true wave. Float logits for wave/circle are 3.352634/3.380653, a margin of only 0.028019. Int8 logits are 3.465810/3.251267, so wave wins. This is a measured near-boundary change, not a claim of exact float/PTQ identity. The board comparison below tests a different requirement: whether the board reproduces the same quantised model.')
heading('Reproducibility and checks')
para('Two training runs produced identical SHA-256 hashes for all four saved model files. Independent checks cover zero tensors, all requested bit widths, negative half-value rounding, accumulator dtype and range, and straight-through gradients. Original team_motion.py and TEAMS.csv hashes match the ZIP. The instructor files are preserved in reference/.')
heading('Important runtime detail')
para('The supplied plain C kernel performs integer dot products with int32 bias, then float32 rescaling between hidden layers. The NumPy int_forward intentionally follows that arithmetic. Calling the whole C path fully fixed-point would be inaccurate. ESP-NN provides the integer multiplier/shift rescaling alternative.')

page(); title('Task 6 - Python versus the board')
para('We exported and uploaded each saved model separately, verified INFO, then sent the same 120 held-out windows through every supported kernel. The demo was only an initial connection check and is excluded from the model comparisons. Timings below include normalisation and all network layers; they are not isolated fully-connected microbenchmarks.')
table([['Model','Python vs C answers','C accuracy','ANSI accuracy','SIMD accuracy'],*[[n,f"{H[n]['python_c_agreement']}/120",f"{R[n]['accuracy']['c']*100:.2f}%",f"{R[n]['accuracy']['ansi']*100:.2f}%" if n!='float' else 'unsupported',f"{R[n]['accuracy']['simd']*100:.2f}%" if n!='float' else 'unsupported'] for n in H]],[62,115,100,111,111])
heading('Q6 - Why quantised agreement is possible')
para('All four plain-C model predictions agree with Python on 120/120 windows. For quantised models, integer products and sums are exact while they stay within int32 range; matching scales, rounding, clipping and input order makes the computation reproducible. The supplied rescaling still uses float32, so we match its operation order too. This check proves predicted-class agreement on these windows, not bitwise equality of all float scores. The result JSON rounds scores to five decimal places.')
heading('Board and method')
para('ESP32-S3, 240 MHz, 8 MB OPI PSRAM, 16 MB flash; Arduino ESP32 core 3.3.5. Native USB failed under Windows, so the measured sketch adds a UART interface with a 4096-byte RX buffer. mlp.h is unchanged. Every model is measured with the same sketch, interface and settings. Each trial uses 200 warm and 100 cold inferences per supported placement/kernel combination. Cold means the supplied 256 KB PSRAM eviction-buffer sweep before timing; it is not a hardware cache-miss counter measurement.')
table([['Model','Initial internal free / largest block','PSRAM size','Max change between trial averages'],*[[n,f"{s['info']['sram_free']} / {s['info']['sram_largest']} bytes",s['info']['psram_size'],f"{s['repeat_max_absolute_percent']:.4f}%"] for n,s in H.items()]],[65,205,95,134])
para('Repeated runs and the exported headers are retained under results/hardware_20261202_195951/. Root results_*.json files contain the second complete trial for each model. The variation above is across the two average timings, not a confidence interval or the largest single-inference variation.')

page(); title('Task 7 - Memory placement')
rows=[['Model','Flash warm / cold, us','SRAM warm / cold, us','PSRAM warm / cold, us']]
for n in H: rows.append([n,*[f'{bench(n,p,"c"):.2f} / {bench(n,p,"c",1):.2f}' for p in ['flash','sram','psram']]])
table(rows,[65,144,145,145]); figure(Path('placement.png'),480)
heading('Q7 - Cache effects: what we actually saw')
para('The warm times do depend on placement in these measurements. Float warm inference is about 6.47 ms in flash, 2.24 ms in SRAM and 3.97 ms in PSRAM. Warm and cold within each placement differ very little. The installed sdkconfig selects a 32 KB data cache; the int8 parameters occupy 41,048 bytes and float parameters 162,968 bytes, so neither entire model fits. Repeated inference can therefore already stream or miss on external weights even without the eviction sweep. SRAM avoids those external accesses. These measurements support a placement effect but cannot isolate every cache/bus cause without hardware counters.')
heading('Q8 - What fits and what 2 MB would mean')
para('All four models fitted in internal SRAM and PSRAM: no placement allocation errors occurred. INFO recorded the actual free bytes and largest block in the previous table; allocation needs a sufficiently large contiguous block plus alignment overhead. A 2 MB model would exceed this board\'s internal SRAM and 32 KB cache. It could remain in flash or be copied to PSRAM if sufficient space remains, but external traffic and cache misses would matter. Copying it to PSRAM would also consume RAM and require startup time; compression, tiling or a smaller model would need new measurements.')

page(); title('Task 8 - Faster maths')
rows=[['Model','C warm, us','ANSI warm, us','SIMD warm, us','C / SIMD','ANSI / SIMD agreement with C']]
for n in ['ptq8','ptq2','qat2']:
    c,a,s=[bench(n,'sram',k) for k in ['c','ansi','simd']]
    rows.append([n,f'{c:.2f}',f'{a:.2f}',f'{s:.2f}',f'{c/s:.2f}x',f"{H[n]['nn_c_agreement']['ansi']}/120; {H[n]['nn_c_agreement']['simd']}/120"])
table(rows,[55,80,80,80,65,139])
heading('Q9 - What produced the speed-up')
c,a,s=[bench('ptq8','sram',k) for k in ['c','ansi','simd']]
para(f'For ptq8 in SRAM, SIMD is {c/s:.2f}x faster than the plain loop. ANSI is also faster ({c/a:.2f}x), showing that implementation details and fixed-point operations matter even without S3 vector instructions. SIMD means single instruction, multiple data: an instruction processes multiple packed integer values together. ESP-NN optimises the hidden layers; the output layer and input normalisation still run through the supplied path, so the whole-network speed-up has limits.')
heading('Q10 - Why the answers can differ')
para('The plain loop rounds a float32-rescaled accumulator once. ESP-NN uses a fixed-point multiplier and shift, with its own two-rounding sequence. Near a rounding threshold, hidden activations can differ by one integer code and change later scores. At 8 bits all three kernels agree on 120/120 answers. At ptq2, ANSI and SIMD agree with C on 112/120; at qat2 they agree on 106/120. Two-bit coarse weights can create ties and small margins that make those changes more visible. Equal overall accuracy does not imply identical answers: ptq2 stays 46/120 correct despite eight changed predictions. Qat2 falls from 75/120 with C to 72/120 with ESP-NN.')
heading('Q11 - Why not the float model?')
para('The selected ESP-NN fully_connected_s8 functions take signed 8-bit inputs and weights with int32 bias and integer rescaling parameters. Float weights cannot be passed to that interface without changing the model representation. The provided runtime therefore enables only the C kernel for the float model; it does not mean the chip cannot perform float arithmetic.')

page(); title('Task 9 - The version we would choose')
rows=[['Model','Actual parameter bytes','Theoretical packed bytes','Plain-C accuracy','Best warm configuration']]
for n,s in H.items():
    packed=162968 if n=='float' else 41048 if n=='ptq8' else 10568
    rows.append([n,s['info']['model_bytes'],packed,f"{s['accuracy']['c']*100:.2f}%",f"{s['best']['avg_us']:.2f} us, {s['best']['place']} + {s['best']['kernel']}"])
table(rows,[55,98,102,90,154]); figure(Path('verdict.png'),480)
heading('Q12 - Packing the two-bit models')
para('The current implementation stores each weight in an int8 byte, so ptq2 and qat2 are not smaller than ptq8. Four two-bit codes could be stored in each byte, mapping codes back to -1, 0 and +1 and reserving one code. Weights would use 10,160 bytes and int32 biases another 408 bytes: 10,568 parameter bytes before metadata/alignment. At inference we would need shifts, masks and sign/code conversion, or unpack blocks into a scratch buffer. That costs instructions and possibly RAM; the packed representation cannot be fed directly to the existing ESP-NN int8 kernel. No packed inference is implemented here.')
heading('Q13 - Our verdict')
para('We would choose ptq8, SRAM placement and SIMD. It gives 92.5% accuracy with all three kernels, uses 41,048 parameter bytes and its fastest measured end-to-end inference is 763.04 us. The plain-C float model is larger and slower in its best placement. QAT rescues some 2-bit accuracy, but that model still has lower accuracy and no actual storage benefit as built. The verdict plot uses C accuracy as specified by the notebook; kernel-specific accuracy must also be considered, especially qat2\'s 60% SIMD result. For a real doorbell we would validate on representative measured IMU data, not treat synthetic held-out accuracy as deployment proof.')

page(); title('What broke, what we changed')
table([['Problem / observation','Fix or interpretation'],['Native USB COM5 could not be configured; Windows error 31. BOOT/RESET did not resolve it.','Used one cable on COM/UART (COM6). Added Serial0 and independent line accumulators to the sketch; upload verification and full demo run passed.'],['Serial command helper changed device timeout settings even after ordinary commands.','Retained a fixed finite read timeout and used a logical deadline across reads, avoiding Windows port reconfiguration. Tested delayed/partial reply and no-reply cases.'],['The term integer-only did not match every operation in the supplied C kernel.','Matched its float32 rescaling explicitly and documented the distinction from ESP-NN fixed-point rescaling.'],['8-bit PTQ differed from float on one held-out example.','Audited dtypes, grid reconstruction, clipping and logits. Reported the measured near-boundary change instead of altering the test set or claiming exact agreement.'],['Packed-size shortcut treated biases like low-bit weights.','Kept int32 biases at four bytes each in the theoretical packed estimate.'],['Warm/cold timing did not follow a simple cache story.','Reported actual values and the 32 KB installed cache configuration; qualified the explanation rather than editing results.']],[190,309])
heading('LLM log - questions, answers and corrections')
para('We asked the assistant to read the kit, explain scales and bias units, implement the NumPy quantiser and STE, predict low-bit accuracy and hardware behaviour, debug USB communication, run measurements and prepare the report. It predicted substantial 2-bit PTQ loss and partial QAT recovery; those occurred. It predicted a possible warm cache advantage, but inspection showed the model exceeds the installed cache and the measured warm/cold differences were tiny. It predicted the float model might stress contiguous SRAM; in fact all four models fitted. It initially described 8-bit agreement broadly; the exact measured answer is 119/120 versus float and 120/120 between Python and board C.')
para('LLM_LOG.md contains the timestamped before-measurement predictions, later corrections and assistance scope. Source artifacts, not predicted figures, determine every table. The assistant performed code generation, tests, training, firmware build/upload, board measurements, analysis and report drafting. The team performed physical cable and BOOT/RESET actions. No independent student implementation, video or oral explanation has been fabricated.')

page(); title('Team responsibilities and review')
para('The team requested an equal division. These are agreed responsibilities for review and explanation; they are not invented claims that every activity has already been independently completed.')
table([['Member','Equal review responsibility'],['Priyanshi Gupta','Review Team 4 data, normalisation and gesture plots; explain sensor patterns, results and limitations; review the final report.'],['Swayam Goyal','Review quantise_tensor, calibration, bias units and PTQ; reproduce dtype/range checks and explain the bit-width trade-off.'],['Yash Bhalotia','Review fake_quant, STE and QAT; check model export and explain the accuracy recovery and its limits.'],['Yash Purwar','Review uploads, board/Python agreement, placements, kernels and repeat timings; organise reproducible evidence and the team video.']],[130,369])
para('Before submission, every member should run their assigned checks, explain their code and review the other three areas. The assignment permits any member to be asked any step. The 3-5 minute video still needs all four members speaking, with INFO for at least ptq2 and qat2 and completed run_on_board.py runs. Video recording, Drive sharing and form submission are pending.')
heading('Evidence and reproducibility')
para('doorbell_gesture.ipynb contains training and board-analysis outputs. model_float.npz, model_ptq8.npz, model_ptq2.npz and model_qat2.npz hold the four trained models. Root results_float.json, results_ptq8.json, results_ptq2.json and results_qat2.json contain the second measured runs. The hardware workflow folder retains both runs, build/upload logs and each exported header. results/model_audit.json and results/hardware_summary.json record numerical checks. The final sketch header is qat2, matching the model left on the board. No test windows were removed.')

explanations={
 'def ':'Defines the function and its inputs.',
 '"""':'States what the function returns and the arithmetic it follows.',
 'if not 2':'Rejects unsupported weight precision.',
 "raise ValueError":'Stops with an explicit input error.',
 'W = np.asarray':'Uses float32 weights, matching the exported source representation.',
 'qmax =':'Sets the symmetric integer limit; two bits give qmax=1.',
 'peak = float':'Finds the largest absolute weight in this tensor.',
 'scale = np.float32':'Maps that peak to qmax; a zero tensor uses a safe positive scale.',
 'Wq = np.clip':'Rounds with floor(v+0.5), clips to the legal grid and stores int8.',
 'return Wq':'Returns both the integer weights and their real-value scale.',
 'A = np.asarray':'Sets the working activation array and dtype.',
 'ranges =':'Starts the list of calibration ranges.',
 'for i, (W, b)':'Visits the layers in order.',
 'ranges.append':'Records the largest absolute input entering the current layer.',
 'A = A @':'Runs the float affine layer on calibration examples.',
 'if i < len':'Only hidden layers use ReLU.',
 'A = np.maximum':'Applies ReLU by replacing negative values with zero.',
 'return ranges':'Returns one input range per layer.',
 'layers =':'Starts the exported quantised-layer list.',
 'for (W, b)':'Pairs each layer with its calibrated input range.',
 'Wq, w_scale':'Calls our own symmetric tensor quantiser.',
 'in_scale =':'Maps calibrated activation magnitude to the signed 8-bit limit 127.',
 'units =':'Computes the real-value unit represented by one accumulator count.',
 'rounded =':'Expresses the float bias in accumulator units and rounds it.',
 'if np.any':'Checks the bias can be represented safely before casting.',
 'raise OverflowError':'Rejects an out-of-range bias rather than silently wrapping it.',
 'layers.append':'Stores the weights, scales and bias for this layer.',
 'bq=rounded':'Casts the checked bias to int32 and completes the layer record.',
 'return layers':'Returns the complete quantised network.',
 'for i, L':'Runs the quantised layers in order.',
 'acc =':'Casts before multiplication, takes integer dot products and adds int32 bias.',
 'product =':'Computes the accumulator-to-real scale from saved input and weight scales.',
 'if i ==':'Identifies the final layer, which returns scores without ReLU.',
 'return acc':'Converts final accumulators to float32 scores for comparison.',
 'M =':'Calculates the hidden-layer rescale factor in float32, like model.h.',
 'A = np.clip':'Combines floor(v+0.5), ReLU and 8-bit saturation for the next layer.',
 '0, 127)':'Finishes clipping to the nonnegative activation range and casts int8.',
 'peak = torch':'Treats the range as a detached constant on the same dtype/device.',
 'scale = torch':'Chooses a safe tensor scale without dividing by zero.',
 'q = torch':'Rounds, clips and dequantises to simulate low precision during training.',
 'return x +':'Uses q in the forward pass and identity gradient through x in backward.'}
page(); title('Appendix - The four TODO sections, line by line')
para('These are assistant-prepared explanations of the implemented code, for team review. TODO 2 contains two functions, so the four sections contain five function definitions. The board\'s supplied rescaling detail is preserved, not hidden.')
for index,label in [(8,'TODO 1 - quantise_tensor'),(11,'TODO 2 - calibrate and quantise'),(14,'TODO 3 - int_forward'),(20,'TODO 4 - fake_quant')]:
    if index!=8: page()
    heading(label)
    source=''.join(NB['cells'][index]['source'])
    rows=[['Executable line','Explanation']]
    for line in source.splitlines():
        stripped=line.strip()
        if not stripped or stripped.startswith('#') or stripped.startswith('def quantise_input') or stripped.startswith('return np.clip'): continue
        note=next((v for prefix,v in explanations.items() if stripped.startswith(prefix)),'Continues the expression on the preceding line.')
        rows.append([line,note])
    table(rows,[265,234],True)

def footer(canvas,doc):
    canvas.setFont('Arial',8); canvas.setFillColor(blue)
    canvas.drawString(48,27,'EdgeX | Team 4 | Assignments 3 and 4 | 2 December 2026')
    canvas.drawRightString(547,27,str(doc.page))
path=OUT/'team_04_assignments_3_4_report.pdf'
SimpleDocTemplate(str(path),pagesize=A4,leftMargin=48,rightMargin=48,topMargin=40,bottomMargin=48,title='The Doorbell That Reads Your Hand - Team 4',author='EdgeX Team 4').build(story,onFirstPage=footer,onLaterPages=footer)
reader=PdfReader(path); text='\n'.join(p.extract_text() for p in reader.pages)
for q in range(1,14): assert f'Q{q} ' in text,(q,'missing question')
assert 'TODO 4' in text and '119/120' in text and '120/120' in text
print(path, len(reader.pages),'pages',path.stat().st_size,'bytes')
