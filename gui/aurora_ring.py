import customtkinter as ctk
import math
import random

class AuroraRing(ctk.CTkCanvas):
    """
    Cinematic aurora visualizer with breathing effect
    Inspired by the reference image - glowing ring with particle field
    """
    
    def __init__(self, parent, size=400, **kwargs):
        self.size = size
        self.center = size // 2
        self.max_radius = size // 2 - 40
        
        super().__init__(
            parent, 
            width=size, 
            height=size, 
            bg="#050505",
            highlightthickness=0,
            **kwargs
        )
        
        # Animation state
        self.state = "idle"  # idle, listening, thinking, speaking
        self.breath_phase = 0.0
        self.particles = []
        
        # Color palette (Aurora: Violet, Blue, Cyan, Donna Pink)
        self.colors = {
            "primary": "#8B5CF6",      # Violet
            "secondary": "#3B82F6",    # Blue  
            "tertiary": "#06b6d4",     # Cyan
            "donna": "#ec4899",        # Pink (Donna signature)
            "glow": "#a855f7",         # Light purple
            "core": "#ffffff"
        }
        
        self.setup_rings()
        self.init_particles()
        self.animate()
        
    def setup_rings(self):
        """Create ring layers"""
        # Outer glow (diffuse)
        self.outer_glow = self.create_oval(0, 0, 0, 0, outline="", fill="")
        
        # Main aurora ring
        self.main_ring = self.create_oval(
            self.center - self.max_radius, self.center - self.max_radius,
            self.center + self.max_radius, self.center + self.max_radius,
            outline=self.colors["primary"], width=3, fill=""
        )
        
        # Secondary ring
        self.second_ring = self.create_oval(
            self.center - self.max_radius * 0.85, self.center - self.max_radius * 0.85,
            self.center + self.max_radius * 0.85, self.center + self.max_radius * 0.85,
            outline=self.colors["secondary"], width=2, fill=""
        )
        
        # Inner ring
        self.inner_ring = self.create_oval(
            self.center - 30, self.center - 30,
            self.center + 30, self.center + 30,
            outline=self.colors["tertiary"], width=2, fill=""
        )
        
        # Core dot
        self.core = self.create_oval(
            self.center - 6, self.center - 6,
            self.center + 6, self.center + 6,
            fill=self.colors["donna"], outline=""
        )
        
    def init_particles(self):
        """Initialize floating particles"""
        for _ in range(40):
            particle = {
                "angle": random.uniform(0, 2 * math.pi),
                "dist": random.uniform(self.max_radius * 0.3, self.max_radius * 1.2),
                "speed": random.uniform(0.002, 0.01),
                "size": random.randint(1, 3),
                "offset": random.uniform(0, 2 * math.pi)
            }
            self.particles.append(particle)
            
    def update_state(self, new_state: str):
        """Update visual state"""
        self.state = new_state
        
        if new_state == "listening":
            self.itemconfig(self.main_ring, outline=self.colors["donna"])
            self.itemconfig(self.inner_ring, outline=self.colors["donna"])
        elif new_state == "speaking":
            self.itemconfig(self.main_ring, outline=self.colors["tertiary"])
            self.itemconfig(self.inner_ring, outline=self.colors["tertiary"])
        elif new_state == "thinking":
            self.itemconfig(self.main_ring, outline=self.colors["secondary"])
        else:
            self.itemconfig(self.main_ring, outline=self.colors["primary"])
            self.itemconfig(self.inner_ring, outline=self.colors["tertiary"])
            
    def get_breath_scale(self):
        """Calculate breathing animation"""
        if self.state == "idle":
            return 1.0 + 0.04 * math.sin(self.breath_phase * 0.5)
        elif self.state == "listening":
            return 1.0 + 0.08 * math.sin(self.breath_phase * 3.0)
        elif self.state == "speaking":
            return 1.0 + 0.06 * math.sin(self.breath_phase * 5.0)
        else:  # thinking
            return 1.0 + 0.02 * math.sin(self.breath_phase * 0.3)
            
    def animate(self):
        """Animation loop"""
        self.breath_phase += 0.08
        
        # Breathing scales
        main_scale = self.get_breath_scale()
        sec_scale = 1.0 + 0.03 * math.sin(self.breath_phase + math.pi)
        inner_scale = 1.0 + 0.05 * math.sin(self.breath_phase * 2)
        
        # Update main ring
        r = self.max_radius * main_scale
        self.coords(self.main_ring,
            self.center - r, self.center - r,
            self.center + r, self.center + r)
            
        # Update secondary
        r2 = self.max_radius * 0.85 * sec_scale
        offset = 10 * math.sin(self.breath_phase * 0.5)
        self.coords(self.second_ring,
            self.center - r2 + offset, self.center - r2,
            self.center + r2 + offset, self.center + r2)
            
        # Update inner
        r3 = 30 * inner_scale
        self.coords(self.inner_ring,
            self.center - r3, self.center - r3,
            self.center + r3, self.center + r3)
            
        # Animate particles
        self.draw_particles()
        
        self.after(30, self.animate)  # ~33fps
        
    def draw_particles(self):
        """Draw ambient particles"""
        self.delete("particle")
        
        for p in self.particles:
            # Update
            p["angle"] += p["speed"]
            breathe = 1 + 0.1 * math.sin(self.breath_phase + p["offset"])
            dist = p["dist"] * breathe
            
            x = self.center + math.cos(p["angle"]) * dist
            y = self.center + math.sin(p["angle"]) * dist
            
            # Draw
            size = p["size"] * (0.8 + 0.4 * math.sin(self.breath_phase * 2 + p["offset"]))
            color = self.colors["secondary"] if random.random() > 0.3 else self.colors["tertiary"]
            
            self.create_oval(
                x-size, y-size, x+size, y+size,
                fill=color, outline="", tags="particle", stipple="gray50"
            )
            
        self.tag_lower("particle")
