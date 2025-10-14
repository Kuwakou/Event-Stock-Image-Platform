from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, DecimalField, SubmitField
from wtforms.validators import DataRequired, Length, Optional, NumberRange
from flask_wtf.file import FileField, FileRequired, FileAllowed

_stripper = lambda v: v.strip() if isinstance(v, str) else v

ALLOWED = ['jpg','jpeg','png','webp','gif']
resolutions = [
        ('6000x4000','6000x4000'),
        ('4096x2731','4096x2731'),
        ('4000x2667','4000x2667'),
        ('3840x2160','3840x2160'),
        ('2048x2048','2048x2048'),
    ]

class VendorUploadFormDB(FlaskForm):
    title = StringField(
        'Title',
        filters=[_stripper],
        validators=[DataRequired(message="Title is required."), Length(max=200)]
    )
    description = TextAreaField('Description', filters=[_stripper], validators=[Optional()])
    event_id = SelectField('Event', coerce=int, validators=[DataRequired()])
    resolution = SelectField('Resolution', choices=[...], validators=[DataRequired()])
    fmt = SelectField('Format', choices=[('jpg','JPG'),('png','PNG'),('webp','WEBP')], validators=[DataRequired()])
    price = DecimalField('Price', places=2, validators=[Optional(), NumberRange(min=0)])
    image = FileField(
        'Image',
        validators=[
            FileRequired(message="Image file is required."),
            FileAllowed(ALLOWED, "Only images are allowed (jpg, jpeg, png, webp, gif).")
        ]
    )
    submit = SubmitField('Upload Image')

class VendorEditFormDB(FlaskForm):
    title = StringField('Title', filters=[_stripper], validators=[DataRequired(), Length(max=200)])
    description = TextAreaField('Description', validators=[Optional()])
    event_id = SelectField('Event', coerce=int, validators=[DataRequired()])
    resolution = SelectField('Resolution', choices=resolutions, validators=[DataRequired()])
    fmt = SelectField('Format', choices=[('jpg','JPG'),('png','PNG'),('webp','WEBP')], validators=[DataRequired()])
    price = DecimalField('Price', places=2, validators=[Optional(), NumberRange(min=0)])
    image = FileField('Image', validators=[Optional(), FileAllowed(ALLOWED, 'Images only!')])
    submit = SubmitField('Save changes')
