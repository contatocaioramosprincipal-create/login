from comfy_bridge import run
import comfy_bridge as c
p=[
('executive','wide angle architectural photograph of a sophisticated modern office, warm walnut panels and green glass, natural daylight, realistic photographic texture, empty space for titles'),
('medical','photorealistic modern private medical clinic reception, refined natural oak, white stone, plants, realistic sunlight, architectural photography, no patients'),
('lab','photorealistic scientific laboratory with precision microscope, optical glass and cool natural light, realistic materials, no people'),
('macro','extreme macro photograph of precision machined brushed metal, subtle emerald reflections, realistic scratches, luxury advertising photography'),
('keyboard','close-up photograph of hands typing on a clean black computer keyboard, natural anatomy, cinematic side light, premium commercial photography'),
('glass','macro photograph of a translucent dark green optical glass prism on polished stone, physically plausible refraction and caustics'),
('server','photorealistic data center corridor, black server racks, soft green status lights, long perspective, balanced contrast, no readable text'),
('desk','editorial photograph of premium desk with closed notebook, elegant pen, coffee and soft natural light, cinematic composition'),
('architect','low angle architectural photograph of contemporary glass facade, strong geometric perspective, warm sky reflections, real materials'),
('male','editorial portrait of adult male executive wearing charcoal suit, realistic skin and hair, natural window light, understated green tones'),
('team','photorealistic candid professional team meeting around table in modern studio, natural human proportions, natural light, no signage'),
('phone','luxury product photograph of unbranded matte black smartphone on dark emerald marble, precise material detail and realistic reflections'),
('lens','close-up photograph of professional camera lens, black machined metal, subtle emerald optical reflections, macro photography'),
('office-night','photorealistic executive office at dusk, city skyline, warm practical lights, subtle green accents, realistic glass reflections'),
('fabric','macro photograph of dark charcoal woven fabric next to brushed metal, tactile texture, shallow depth of field'),
('architecture-interior','photorealistic minimalist concrete staircase and glass railing, warm sunlight, geometric framing, realistic architectural photograph'),
('studio','photorealistic black product photography studio with softboxes reflected in polished floor, single dark emerald pedestal, cinematic composition')]
c.URL="http://127.0.0.1:18189"
orig=c.graph
def high(prompt,seed):
 g=orig(prompt,seed);g['6']['inputs'].update(width=1280,height=736);return g
c.graph=high
for i,(name,prompt) in enumerate(p):
 try:run(name,prompt+'; high quality photography, no logos, no typography',6610+i)
 except Exception as e:print('FAIL',name,repr(e),flush=True)
