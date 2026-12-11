from ursina import *
import random
import math

app = Ursina(size=(1000, 720), borderless=False, fullscreen=False)
window.title = "Simulateur Lotto 3D - Brassage Haute Vitesse (Stable)"
camera.background_color = color.rgb(15, 20, 30)

# Éclairage 3D
DirectionalLight(y=3, z=-4, shadows=False)
AmbientLight(color=color.rgba(160, 160, 160, 255))

# Paramètres physiques
RAYON_SPHERE = 5.0
RAYON_BOULE = 0.38
GRAVITE = -14.0
FRICTION = 0.65
AMORTISSEMENT = 0.992
VITESSE_MAX = 22.0 # Limite de sécurité anti-crash
ROTATION_MAX = 3500.0 # Limite de sécurité pour le tournoiement

# Sphère visible en fil de fer bleu clair
sphere_visuelle = Entity(
    model='sphere', 
    scale=RAYON_SPHERE * 2, 
    color=color.rgba(80, 170, 255, 110),
    wireframe=True
)

# Tube d'extraction au sommet
tube_extraction = Entity(
    model='cube', 
    position=(0, RAYON_SPHERE + 0.6, 0), 
    scale=(1.1, 1.4, 1.1), 
    color=color.rgba(255, 255, 100, 160),
    wireframe=True
)

# Caméra
pivot_camera = Entity()
camera.parent = pivot_camera
camera.position = (0, 0, -21)

boules = []
numeros_tires = []

# Contrôles interactifs (3 Curseurs)
slider_air = Slider(min=0, max=50, default=28, text="Souffle Air", position=(-0.62, -0.31), scale=0.80, dynamic=True)
slider_rotation = Slider(min=0, max=3000, default=1800, text="Tournoiement", position=(-0.62, -0.38), scale=0.80, dynamic=True)
slider_vitesse = Slider(min=0.05, max=2.5, default=1.2, text="Vitesse Sim", position=(-0.62, -0.45), scale=0.80, dynamic=True)

texte_resultat = Text(text="Numeros tires : Aucun", position=(-0.65, 0.45), scale=1.3, color=color.yellow)
Text(text="Clic droit + souris : Pivoter la sphere", position=(0.15, -0.44), scale=0.9, color=color.light_gray)

def limiter_vecteur(v, max_val):
    longueur = v.length()
    if math.isnan(longueur) or math.isinf(longueur):
        return Vec3(0, 0, 0)
    if longueur > max_val:
        return v.normalized() * max_val
    return v

def creer_boules():
    global boules, numeros_tires
    for b in boules:
        destroy(b)
    boules.clear()
    numeros_tires.clear()
    texte_resultat.text = "Numeros tires : Aucun"
    
    for i in range(1, 46):
        angle = i * 0.5
        r = (i % 5) * 0.4
        pos_depart = Vec3(math.cos(angle) * r, 2.0 + (i * 0.05), math.sin(angle) * r)
        
        b = Entity(
            model='sphere',
            scale=RAYON_BOULE * 2,
            position=pos_depart,
            color=color.hsv((i * 8) % 360, 0.85, 0.95)
        )
        Text(parent=b, text=str(i), scale=14, origin=(0, 0), z=-0.52, color=color.black)
        Text(parent=b, text=str(i), scale=14, origin=(0, 0), z=0.52, rotation_y=180, color=color.black)
        
        b.numero = i
        b.vel = Vec3(random.uniform(-2, 2), 0, random.uniform(-2, 2))
        b.rot_vel = Vec3(random.uniform(-500, 500), random.uniform(-500, 500), random.uniform(-500, 500))
        b.active = True
        boules.append(b)

def tirer_une_boule():
    actives = [b for b in boules if b.active]
    if not actives:
        return
    
    elue = min(actives, key=lambda b: distance(b.position, Vec3(0, RAYON_SPHERE, 0)))
    elue.active = False
    elue.parent = camera.ui
    elue.scale = 0.048
    elue.position = (-0.60 + (len(numeros_tires) * 0.06), 0.36, 0)
    elue.rotation = Vec3(0, 0, 0)
    
    numeros_tires.append(elue.numero)
    texte_resultat.text = f"Numeros tires : {' - '.join(map(str, numeros_tires))}"

bouton_tirer = Button(text="Donner un numero", color=color.azure, scale=(0.26, 0.065), position=(0.50, 0.43))
bouton_tirer.on_click = tirer_une_boule

bouton_reset = Button(text="Reinitialiser", color=color.orange, scale=(0.20, 0.055), position=(0.53, 0.35))
bouton_reset.on_click = creer_boules

creer_boules()

def update():
    dt = min(time.dt, 0.03) * slider_vitesse.value
    force_air = slider_air.value
    force_rot = slider_rotation.value
    
    if held_keys['right mouse']:
        pivot_camera.rotation_y += mouse.velocity[0] * 150
        pivot_camera.rotation_x -= mouse.velocity[1] * 150

    for i, b in enumerate(boules):
        if not b.active:
            continue
            
        # 1. Gravité
        b.vel.y += GRAVITE * dt
        
        # 2. Flux d'air ascendant et tournoiement
        dist_centre_xz = math.sqrt(b.x**2 + b.z**2)
        if dist_centre_xz < 2.4 and b.y < 3.4:
            facteur_hauteur = max(0.25, (RAYON_SPHERE - b.y) / (RAYON_SPHERE * 2))
            b.vel.y += force_air * facteur_hauteur * 2.0 * dt
            
            if b.y > 1.2:
                b.vel.x += (b.x * 2.0 + random.uniform(-4, 4)) * dt
                b.vel.z += (b.z * 2.0 + random.uniform(-4, 4)) * dt
                
            b.rot_vel += Vec3(
                random.uniform(-force_rot, force_rot),
                random.uniform(-force_rot, force_rot),
                random.uniform(-force_rot, force_rot)
            ) * dt * 3
            
        # 3. Effet Magnus sécurisé
        effet_magnus = limiter_vecteur(b.rot_vel.cross(b.vel) * 0.0003, 15.0)
        b.vel += effet_magnus * dt

        # 4. Amortissement et plafonnement anti-crash
        b.vel = limiter_vecteur(b.vel * AMORTISSEMENT, VITESSE_MAX)
        b.rot_vel = limiter_vecteur(b.rot_vel * 0.985, ROTATION_MAX)

        # Déplacement et rotation
        b.position += b.vel * dt
        b.rotation += b.rot_vel * dt
        
        # 5. Rebond et frottement sur la paroi
        dist_origine = b.position.length()
        limite = RAYON_SPHERE - RAYON_BOULE
        if dist_origine > limite:
            normale = b.position.normalized() if dist_origine > 0.001 else Vec3(0, 1, 0)
            b.position = normale * limite
            
            v_normale = normale * b.vel.dot(normale)
            v_tangente = b.vel - v_normale
            b.rot_vel += v_tangente.cross(normale) * (FRICTION * 200)
            b.vel = (b.vel - (v_normale * 2)) * 0.88
            
        # 6. Collisions boule contre boule
        for j in range(i + 1, len(boules)):
            autre = boules[j]
            if not autre.active:
                continue
            diff = b.position - autre.position
            dist = diff.length()
            min_dist = RAYON_BOULE * 2
            if 0.0001 < dist < min_dist:
                normale = diff.normalized()
                chevauchement = min_dist - dist
                b.position += normale * (chevauchement * 0.5)
                autre.position -= normale * (chevauchement * 0.5)
                
                v_rel = b.vel - autre.vel
                impulsion = v_rel.dot(normale)
                
                if impulsion < 0:
                    b.vel -= normale * impulsion * 0.92
                    autre.vel += normale * impulsion * 0.92
                    
                    v_tangente = v_rel - (normale * impulsion)
                    couple_rotation = v_tangente.cross(normale) * (FRICTION * 150)
                    b.rot_vel += couple_rotation
                    autre.rot_vel -= couple_rotation

app.run()

