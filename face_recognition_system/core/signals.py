import os
from django.db.models.signals import post_delete
from django.dispatch import receiver
from .models import Person
from django.db.models.signals import pre_save


@receiver(post_delete, sender=Person)
def delete_all_images(sender, instance, **kwargs):

    folder = f"media/persons/{instance.reg_no}/"

    if os.path.exists(folder):
        import shutil
        shutil.rmtree(folder)




@receiver(pre_save, sender=Person)
def delete_old_image(sender, instance, **kwargs):

    if not instance.pk:
        return

    try:
        old = Person.objects.get(pk=instance.pk)
    except Person.DoesNotExist:
        return

    if old.image and old.image != instance.image:
        if os.path.isfile(old.image.path):
            os.remove(old.image.path)